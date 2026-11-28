from fastapi import FastAPI, Path, HTTPException, Query, Request
import type_logic as tl
from typing import Annotated, TypeAlias
from fastapi.staticfiles import StaticFiles
from config import frontend_path
from setup_db import create_pokemon_table, create_type_sheet, add_pokemon_to_db
from contextlib import asynccontextmanager
from fastapi.middleware.cors import CORSMiddleware
from pydantic import StringConstraints

@asynccontextmanager
async def lifespan(app: FastAPI):
    create_pokemon_table()
    add_pokemon_to_db()
    create_type_sheet()
    app.state.all_pokemon_multipliers = tl.create_all_type_dicts()
    yield

app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:8000", "https://pokeproject-9ac55514.fastapicloud.dev"],
    allow_methods=["*"],
    allow_headers=["*"],
)

PokemonName: TypeAlias = Annotated[str, StringConstraints(min_length=1, max_length=33, pattern = r"^[A-Za-z-]+$")]


#helper
def read_pokemon_multipliers(pokemon_type_info):
    pokemon_type_multipliers = tl.get_type_information(pokemon_type_info)
    pokemon_type_calculation = tl.calculate_typings(pokemon_type_multipliers)
    return pokemon_type_calculation

def add_pokemon_names_to_dict(query, names):
    for name in names:
        pokemon_info = tl.get_pokemon(name)
        query[name] = read_pokemon_multipliers(pokemon_info)

@app.get("/api/pokemon/{pokemon_name}")
def read_pokemon_name(pokemon_name: Annotated[PokemonName, Path()]):
    try:
        pokemon_type_info = tl.get_pokemon(pokemon_name) #used to ensure valid name
    except tl.PokemonNotFound as e:
        raise HTTPException(status_code = e.error_code, detail = e.message)
    type1, type2 = pokemon_type_info
    return {"name": pokemon_name.lower(), "id": tl.get_pokemon_id(pokemon_name), "types": pokemon_type_info, "type1": type1, "type2": type2, "multipliers": read_pokemon_multipliers(pokemon_type_info)}

@app.get("/api/pokemon/{pokemon_name}/typeinfo")
def read_pokemon_type_info(pokemon_name: Annotated[PokemonName, Path()]):
    try:
        pokemon_type_info = tl.get_pokemon(pokemon_name)
    except tl.PokemonNotFound as e:
        raise HTTPException(status_code = e.error_code, detail = e.message)
    type1, type2 = pokemon_type_info
    return {"types": pokemon_type_info, "type1": type1, "type2": type2, "multipliers": read_pokemon_multipliers(pokemon_type_info)}

@app.get("/api/pokemon/")
def read_all_pokemon_names():
    try:
        all_pokemon_names = tl.break_down_string_tuples(tl.fetch_all_pokemon_from_db())
    except tl.PokemonNotFound as e:
        raise HTTPException(status_code = e.error_code, detail = e.message)
    return {"names": all_pokemon_names}

@app.get("/api/team/analyze")
def analyze_pokemon_types(names: Annotated[list[PokemonName], Query()]):
    try:
        query_items = {}
        add_pokemon_names_to_dict(query_items, names)
        team_weaknesses = tl.calculate_team_weakness(query_items)
    except tl.PokemonNotFound as e:
        raise HTTPException(status_code = e.error_code, detail = e.message)
    query_items["team_weakness"] = team_weaknesses
    return query_items

@app.get("/api/team/recommendations")
def read_pokemon_recommendations(names: Annotated[list[PokemonName], Query()], request: Request):
    try:
        query_items = {}
        team = {}
        add_pokemon_names_to_dict(team, names)
        team_weaknesses = tl.calculate_team_weakness(team)
        weakest_types = tl.get_weakest_types(team_weaknesses, names)
        pokemon_recommendations = tl.get_pokemon_recommendations(weakest_types, request.app.state.all_pokemon_multipliers, names)
    except tl.PokemonNotFound as e:
        raise HTTPException(status_code = e.error_code, detail = e.message)
    query_items["recommendations"] = tl.format_pokemon_recommendations(pokemon_recommendations, request.app.state.all_pokemon_multipliers)
    return query_items

app.mount("/", StaticFiles(directory=str(frontend_path), html=True), name="static")

