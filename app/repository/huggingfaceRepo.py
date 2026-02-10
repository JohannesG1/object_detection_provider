from transformers import DetrFeatureExtractor, DetrForObjectDetection, YolosFeatureExtractor, YolosForObjectDetection
from huggingface_hub import HfApi, ModelFilter
from functools import lru_cache
from app.repository.RedisConnection import RedisConnection
from app.globals import config


GB = 1024**3
objectDetTask = 'object-detection'
max_size = 64

class modelRepository:
    def __init__(self):
        self.api = HfApi()
        self.redisCon = RedisConnection()

    def loadExtractor(self, modelName: str, type: str):
            key = f"extractor:{modelName}"
            value = None
            connected = self.redisCon.connected()
            if (connected):
                value = self.redisCon.lookup(key)    
            if value != None:
                return value
            if type == 'detr':
                feature_extractor = DetrFeatureExtractor.from_pretrained(modelName, force_download=True)
            else:
                feature_extractor = YolosFeatureExtractor.from_pretrained(modelName, force_download=True)
            if connected:
                self.redisCon.insert(key=key, value=feature_extractor)
            return feature_extractor

    def loadModel(self, modelName: str, type: str):
        key = f"model:{modelName}"
        value = None
        connected = self.redisCon.connected()
        if (connected):
            value = self.redisCon.lookup(key)    
        if value != None:
            return value
        if type == 'detr':
            model = DetrForObjectDetection.from_pretrained(modelName, force_download=True)
        else:
            model = YolosForObjectDetection.from_pretrained(modelName, force_download=True)
        if connected:
            self.redisCon.insert(key=key, value=model)
        return model


    @lru_cache(maxsize=1)
    def loadAvaliableModelsFromAPI(self):
        filter = ModelFilter(task=objectDetTask)
        models = self.api.list_models(filter=filter)
        return models

    def loadAvaliableModelsWithCacheStatus(self):
        connected = self.redisCon.connected()
        models = self.loadAvaliableModelsFromAPI()
        response = []
        for model in models:
            keyExtractor = f"extractor:{model.modelId}".encode()
            keymodel = f"model:{model.modelId}".encode()
            response.append(
                {
                    'info':model,
                    'cached': self.redisCon.contains(keyExtractor) and self.redisCon.contains(keymodel) if connected else False
                }
            )
        return response
            
    @lru_cache(maxsize=max_size)
    def getTagsForModel(self, modelName: str):
        models = self.loadAvaliableModelsFromAPI()
        for element in models:
            if element.modelId == modelName:
                return element.tags
                          
    @lru_cache(maxsize=max_size)
    def loadModelInfo(self, modelName: str):
        modelFilter = ModelFilter(task=objectDetTask, model_name=modelName)
        models = self.api.list_models(filter=modelFilter)
        for model in models:
            if model.modelId == modelName:
                return model


