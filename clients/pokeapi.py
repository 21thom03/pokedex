import requests, json
from schemas.pokemon import Pokemon
from schemas.type import Type

POKEAPI_URL = "https://pokeapi.co/api/v2"

types = []

def get_pokemon_from_api(number:int) -> {Pokemon, str}:
  api_answer = requests.get(f"{POKEAPI_URL}/pokemon/{number}")
  if api_answer.status_code != requests.codes.ok :
    return None , {
      "status_code" : api_answer.status_code,
      "error" : "Pokemon number non-existent"
      }
  
  pokeapi_info = api_answer.json()

  api_answer = requests.get(f"{POKEAPI_URL}/pokemon-species/{number}")
  if api_answer.status_code != requests.codes.ok :
    return None , {
      "status_code" : api_answer.status_code,
      "error" : "Pokemon inaccesible"
      }
  pokeapi_species_info = api_answer.json()

  name_fr = None
  for name in pokeapi_species_info["names"]:
    if name["language"]["name"]== "fr" :
      name_fr = name["name"]
      break

  previous_evolution = pokeapi_species_info["evolves_from_species"]
  pokemon_previous_evolution = None
  if previous_evolution != None :
    pokemon_previous_evolution = int(previous_evolution["url"].split("/")[-2])
    if pokemon_previous_evolution > 151 : pokemon_previous_evolution = 0
  pokemon_info = Pokemon(
    number = pokeapi_info["id"], 
    name = pokeapi_info["name"],
    name_fr = name_fr,
    types = [types["type"]["name"] for types in pokeapi_info["types"]],
    image_url = pokeapi_info["sprites"]["front_default"],
    height = pokeapi_info["height"],
    weight = pokeapi_info["weight"],
    evolves_from_number = pokemon_previous_evolution
  )
  return pokemon_info, ""

def get_type_from_api(technical_type:str)->Type:
  api_answer = requests.get(f"{POKEAPI_URL}/type/{technical_type}")
  if api_answer.status_code != requests.codes.ok :
    return None , {
      "status_code" : api_answer.status_code,
      "error" : "Pokemon type inaccessible"
      }
  pokeapi_types = api_answer.json()
  for type_name in pokeapi_types["names"]:
    if type_name["language"]["name"]== "fr" :
      pokemon_type = Type(id = pokeapi_types["id"], name=technical_type, name_fr=type_name["name"])
      break

  return pokemon_type, None

def get_evolution_chain_url_from_api(number:int) -> str:
  api_answer = requests.get(f"{POKEAPI_URL}/pokemon-species/{number}")
  if api_answer.status_code != requests.codes.ok :
    return None , {
      "status_code" : api_answer.status_code,
      "error" : "Url inaccessible"
      }
  pokeapi = api_answer.json()
  return pokeapi["evolution_chain"]["url"], None

def get_evolution_chain_from_api(url:str):
  api_answer = requests.get(url)
  if api_answer.status_code != requests.codes.ok :
    return None , {
      "status_code" : api_answer.status_code,
      "error" : "Evolution inaccessible"
      }
  pokeapi_evolv = api_answer.json()
  evolv_chain = list()

  pokemon_chain = pokeapi_evolv["chain"]["evolves_to"]
  for pokemon_evolv in pokemon_chain :
    pokemon_number = int(pokeapi_evolv["chain"]["species"]["url"].split("/")[-2])
    evolv_number = 1

    while(evolv_number != None) :
      if pokemon_evolv == None :
        evolv_number = None
        break
      else :
        evolv_number = int(pokemon_evolv["species"]["url"].split("/")[-2])
        if evolv_number <= 151 and pokemon_number <= 151:
          evolv_chain.append({"from_number" : pokemon_number, "to_number" : evolv_number})
          pokemon_number = evolv_number

        if len(pokemon_evolv["evolves_to"]) > 0 :
          pokemon_evolv = pokemon_evolv["evolves_to"][0] 
        else :
          pokemon_evolv = None

  return evolv_chain, None