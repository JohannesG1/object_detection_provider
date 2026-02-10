import redis, os, pickle
from app.globals import config
# os.getenv('redis-service')

class RedisConnection:

    def __init__(self):
        self.redisConnection = redis.Redis(host=config.redis['host'], port=config.redis['port'], db=0)
    
    def connected (self): 
        try:
            p = self.redisConnection.ping()
            return True
        except Exception as error:
            print("redis connection failed")
            return False

    def contains (self, key):
        try:
            containsKey = self.redisConnection.exists(key)
            return containsKey
        except Exception as ex:
            print(f"Redis search for {key} failed due to {ex}")
        return False

    def lookup(self, key):
        try:
            value = pickle.loads(self.redisConnection.get(key))
            if not value:
                return None
            return value
        except Exception as ex:
            print(f"Redis reading {key} failed due to {ex}")
            return None

    def insert (self, key, value):
        try:
            pickled_object = pickle.dumps(value)
            self.redisConnection.set(key, pickled_object)
            return value
        except Exception as ex:
            print(f"Redis write {key} failed due to {ex}")
        return None

