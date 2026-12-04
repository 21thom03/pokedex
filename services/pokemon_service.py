from repositories.pokemon_repository import get_pokemon_by_number, push_pokemon_to_db, get_type_in_database, \
  get_evolution_from_number_from_db, get_evolution_to_number_from_db, push_type_in_db, push_evolution_in_db, \
  pokemon_evolution_in_db
from clients.pokeapi import get_pokemon_from_api, get_type_from_api, get_evolution_chain_from_api, get_evolution_chain_url_from_api
from schemas.pokemon import Pokemon
from schemas.type import Type

def get_pokemon_service(number:int):
  if get_pokemon_by_number(number):
    return None, {
      "status_code": 404,
      "error": "Pokemon already saved in the database"
    }
  pokemon = get_pokemon_by_number(number)
  if pokemon != None:
    return pokemon, ""
  
  pokemon, error_message = get_pokemon_from_api(number)
  if pokemon == None:
    return None, error_message

  pokemon_types = []
  for pokemon_technical_types in pokemon.types:
    pokemon_types.append(get_type_service(pokemon_technical_types))
  pokemon.types = pokemon_types

  if not(pokemon_evolution_in_db(number)) :
    pokemon_evolution_chain_url, error = get_evolution_chain_url_from_api(number)
    if error != None:
      return None, error
    list_of_evolution, _ = get_evolution_chain_from_api(pokemon_evolution_chain_url)
    if error != None:
      return None, error
    for evolv in list_of_evolution :
      error = push_evolution_in_db(evolv)
      if error != None:
        return None, error
      
  error_message = push_pokemon_to_db(pokemon)
  return pokemon, error_message

def get_type_service(technical_type) -> Type:
  db_type = get_type_in_database(technical_type)
  if db_type != None:
    return db_type

  pokemon_type, _ = get_type_from_api(technical_type)
  _ = push_type_in_db(pokemon_type)
  return pokemon_type.name_fr

def get_evolutions_service(number):
  if not(get_pokemon_by_number(number)):
    return None, {
      "status_code" : 404,
      "error" : f"Pokemon not found in the database"
    }
  evolution_from_number, error = get_minimum_evolution_from_db(number)
  if error :
    return None, error
  if evolution_from_number :
    list_of_evolution = get_evolves_to_number_from_db(evolution_from_number)
  return list_of_evolution, None
  

def get_evolves_to_number_from_db(number:int):
  evo_from_number = get_evolution_to_number_from_db(number)
  pokemon = get_pokemon_by_number(number)
  if not(evo_from_number) :
    return {
    "number": number,
    "name" : pokemon.name_fr if pokemon != None else "?",
    "evolutions" : []
  }

  return {
    "number": number,
    "name" : pokemon.name_fr if pokemon != None else  "?",
    "evolutions" : [get_evolves_to_number_from_db(i) for i in evo_from_number]
  }

def get_minimum_evolution_from_db(number:int):
  minimum_evolve_from_number = None

  while number != None :
    from_evolves, error_message = get_evolution_from_number_from_db(number)
    if error_message != None :
      return None, error_message
    if from_evolves == None:
      break
    minimum_evolve_from_number = from_evolves[0]["from_number"]
    number = from_evolves[0]["from_number"]

  return minimum_evolve_from_number if minimum_evolve_from_number != None else number, None