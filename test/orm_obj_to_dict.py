from models import *

def game_obj_to_dict(obj:Game):
    return{
        "game_id":obj.game_id,
        "game_name":obj.game_name,
        "game_genre":obj.game_genre
    }

def team_obj_to_dict(obj:Team):
    return {
        "team_id": obj.team_id,
        "team_name": obj.team_name,
        "country": obj.country
    }