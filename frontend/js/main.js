import * as render from "./render.js";

const userPokemon = document.getElementById("userpokemon");
const userPokemonBtn = document.getElementById("userbtn");
const filterOptions = document.getElementById("choice");
const filterText = document.getElementById("filter-name");

export let team = [];


userPokemon.addEventListener("keydown", async function(event) {
    if (event.key === "Enter") {
        const added = await render.pokemonHandler(this.value)
        render.updateTeamAnalysis();
        render.renderPokemonRecommendations();
        filterOptions.hidden = false;
        filterText.hidden = false;
    }
})

userPokemonBtn.addEventListener("click", async function() {
    const pokemonName = userPokemon.value;
    const added = await render.pokemonHandler(pokemonName);
    const test = await render.pokemonRecommendations(team);
    render.updateTeamAnalysis();
    render.renderPokemonRecommendations();
    filterOptions.hidden = false;
    filterText.hidden = false;
});

filterOptions.addEventListener("change", function() {
    render.filterByType(this.value);
})


export function deleteButton(btn){
    btn.addEventListener("click", function() {
        const parent = this.parentElement;
        const body = parent.querySelector(":scope > .card-body")
        const pokeToDelete = body.querySelector(":scope > .card-title");

        const updatedTeam = team.filter(p => p.name !== pokeToDelete.innerText);
        team = updatedTeam;
        render.renderTeam(team);
        render.updateTeamAnalysis();
        render.renderPokemonRecommendations();
    })
}

render.populateDataList();