from db.database import get_connection
from schemas.pokemon import Pokemon
from schemas.type import Type
import json

def get_all_pokemons():
  connection = get_connection()
  cursor = connection.cursor()
  try :
    cursor.execute(
      """
        SELECT * FROM pokemon ORDER BY number
      """
    )
    pokemon_json = cursor.fetchall()
    connection.commit()
  except Exception as e :
    connection.rollback()
    error_message = {
      "status_code" : 400,
      "error" : f"Error with database : {e}"
    }
  connection.close()
  if not (len(pokemon_json) > 0):
    return None, error_message
  
  all_pokemon = [] 
  for pokemon in pokemon_json :
    all_pokemon.append(Pokemon(
        number=pokemon["number"],
        name= pokemon["name"],
        name_fr= pokemon["name_fr"],
        types= json.loads(pokemon["types"]),
        image_url= pokemon["image_url"],
        height= pokemon["height"],
        weight= pokemon["weight"],
        evolves_from_number= pokemon["evolves_from_number"],
      ))
  return all_pokemon, None

def get_pokemon_by_number(number) -> Pokemon:
  connection = get_connection()
  cursor = connection.cursor()
  cursor.execute(
    """
      SELECT * FROM pokemon WHERE number == ?
    """,
    (
      number,
    )
  )
  pokemon_json = cursor.fetchone()
  connection.commit()
  connection.close()
  if(pokemon_json is None):
    return None
  return Pokemon(
      number=pokemon_json["number"],
      name= pokemon_json["name"],
      name_fr= pokemon_json["name_fr"],
      types= json.loads(pokemon_json["types"]),
      image_url= pokemon_json["image_url"],
      height= pokemon_json["height"],
      weight= pokemon_json["weight"],
      evolves_from_number= pokemon_json["evolves_from_number"],
    )

def get_type_in_database(technical_type:str) -> dict:
  connection = get_connection()
  cursor = connection.cursor()
  cursor.execute(
    """
      SELECT * FROM pokemon_types WHERE name == ?
    """,
    (
      technical_type,
    )
  )
  type_json = cursor.fetchone()
  connection.commit()
  connection.close()
  if(type_json is None):
    return None
  return type_json["name_fr"]

def get_tallest_pokemon():
  connection = get_connection()
  cursor = connection.cursor()
  try :
    cursor.execute(
      """
        SELECT *, MAX(height) FROM pokemon
      """
    )
    pokemon_json = cursor.fetchone()
    connection.commit()
  except Exception as e :
    connection.rollback()
    error_message = {
      "status_code" : 400,
      "error" : f"Error with database : {e}"
    }
    connection.close()
    return None, error_message
  connection.close()
  return pokemon_json, None

def get_heaviest_pokemon():
  connection = get_connection()
  cursor = connection.cursor()
  try :
    cursor.execute(
      """
        SELECT *, MAX(weight) FROM pokemon
      """
    )
    pokemon_json = cursor.fetchone()
    connection.commit()
  except Exception as e :
    connection.rollback()
    error_message = {
      "status_code" : 400,
      "error" : f"Error with database : {e}"
    }
    connection.close()
    return None, error_message
  connection.close()
  return pokemon_json, None

def get_highest_pokemon():
  connection = get_connection()
  cursor = connection.cursor()
  try :
    cursor.execute(
      """
        SELECT *, MAX(number) FROM pokemon
      """
    )
    pokemon_json = cursor.fetchone()
    connection.commit()
  except Exception as e :
    connection.rollback()
    error_message = {
      "status_code" : 400,
      "error" : f"Error with database : {e}"
    }
    connection.close()
    return None, error_message
  connection.close()
  return pokemon_json, None

def get_pokemon_using_filter(    
    filters : list[dict]):
  sql_filter = str("WHERE ")
  for filter in filters :
    if filter["value"] != None:
      if sql_filter != "WHERE ":
        sql_filter += "and "
      sql_filter += filter["name"] + filter["value"]

  connection = get_connection()
  cursor = connection.cursor()
  try :
    cursor.execute(
      f"""
        SELECT * FROM pokemon {sql_filter if sql_filter != "WHERE " else ""}
      """
    )
    pokemon_json = cursor.fetchall()
    connection.commit()
  except Exception as e :
    connection.rollback()
    error_message = {
      "status_code" : 400,
      "error" : f"Error with database : {e}"
    }
    connection.close()
    return None, error_message
  connection.close()
  return pokemon_json, None

def get_evolution_from_number_from_db(number:int) :
  connection = get_connection()
  cursor = connection.cursor()
  try :
    cursor.execute(
      """
        SELECT * FROM pokemon_evolutions WHERE to_number == ?
      """,
      (number,)
    )
    pokemon_evolves = cursor.fetchall()
    connection.commit()
  except Exception as e :
    connection.rollback()
    error_message = {
      "status_code" : 400,
      "error" : f"Error with database : {e}"
    }
    connection.close()
    return None, error_message
  connection.close()
  return_evolves = list()
  for evolves in pokemon_evolves:
    return_evolves.append({"from_number":evolves[0], "to_number":evolves[1]})
  return return_evolves if len(return_evolves) > 0 else None, None

def get_evolution_to_number_from_db(number:int) :
  connection = get_connection()
  cursor = connection.cursor()
  try :
    cursor.execute(
      """
        SELECT to_number FROM pokemon_evolutions WHERE from_number == ?
      """,
      (number,)
    )
    pokemon_evolves = cursor.fetchall()
    connection.commit()
  except Exception as e :
    connection.rollback()
    error_message = {
      "status_code" : 400,
      "error" : f"Error with database : {e}"
    }
    connection.close()
    return None
  connection.close()
  return [evolves["to_number"] for evolves in pokemon_evolves]

def pokemon_evolution_in_db(number:int):
  connection = get_connection()
  cursor = connection.cursor()
  try :
    cursor.execute(
      """
        SELECT to_number FROM pokemon_evolutions WHERE from_number == ? or to_number == ?
      """,
      (number,number,)
    )
    pokemon_evolves = cursor.fetchone()
    connection.commit()
  except Exception as e :
    connection.rollback()
    return False
    connection.close()
  if pokemon_evolves :
    return True
  return False

def push_pokemon_to_db(pokemon:Pokemon) -> dict:
  error_message = None
  connection = get_connection()
  cursor = connection.cursor()
  try :
    cursor.execute(
      """
        INSERT INTO pokemon
        (
          number,
          name,
          name_fr,
          types,
          image_url,
          height,
          weight,
          evolves_from_number
        )
        VALUES (? ,? ,? ,? ,? ,? ,? ,?)
      """,
      (
        pokemon.number,
        pokemon.name,
        pokemon.name_fr,
        json.dumps(pokemon.types),
        pokemon.image_url,
        pokemon.height,
        pokemon.weight,
        pokemon.evolves_from_number
      )
    )
    connection.commit()
  except Exception as e :
    connection.rollback()
    error_message = {
      "status_code" : 400,
      "error" : f"Error with database : {e}"
    }
  connection.close()
  return error_message

def push_type_in_db(pokemon_type:Type) -> dict:
  error_message = None
  connection = get_connection()
  cursor = connection.cursor()
  try :
    cursor.execute(
      """
        INSERT INTO pokemon_types
        (
          id,
          name,
          name_fr
        )
        VALUES (? ,? ,?)
      """,
      (
        pokemon_type.id,
        pokemon_type.name,
        pokemon_type.name_fr,
      )
    )
    connection.commit()
  except Exception as e :
    connection.rollback()
    error_message = {
      "status_code" : 400,
      "error" : f"Error with database : {e}"
    }
  connection.close()
  return error_message

def push_evolution_in_db(evolve:dict) -> dict:
  error_message = None
  connection = get_connection()
  cursor = connection.cursor()
  try :
    cursor.execute(
      """
        INSERT INTO pokemon_evolutions
        (
          from_number,
          to_number
        )
        VALUES (? ,?)
      """,
      (
        evolve["from_number"],
        evolve["to_number"]
      )
    )
    connection.commit()
  except Exception as e :
    connection.rollback()
    error_message = {
      "status_code" : 400,
      "error" : f"Error with database : {e}"
    }
  connection.close()
  return error_message