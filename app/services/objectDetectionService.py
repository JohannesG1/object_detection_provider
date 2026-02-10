import torch
from PIL import ImageDraw
import io
from app.globals import config
from app.dataTransfer.ResponseObjects import FoundElement, ModelBaseInfo, ModelInfo


class ObjectDetectionService:

    def __init__(self, repository):
        self.modelRepository = repository
        if config.dopreload:
            self.preloadModels()
            
        if torch.cuda.is_available():
            print('Using gpu')
        else: 
            print('using cpu')

    def preloadModels(self):
        try: 
            for element in config.preLoadedModels:
                type = self.loadModelType(modelName=element)
                if type == None: 
                    continue
                self.modelRepository.loadExtractor(modelName=element, type=type)
                self.modelRepository.loadModel(modelName=element, type=type)

        except ValueError:
            print(ValueError)
            return None

    def loadAvaliableModels(self):
        try:
            models = self.modelRepository.loadAvaliableModelsWithCacheStatus()
            usableModels = []
            for model in models:
                if any(implemented in model['info'].tags for implemented in config.implementedModels):
                    if model['info'].modelId not in config.notSupportedModels:
                        usableModels.append(ModelBaseInfo(
                            modelname = model['info'].modelId,
                            cached = model['cached']
                            ))
            
            return usableModels
        except ValueError:
            print(ValueError)
            return None
    
    def loadModelType(self, modelName: str):
        try:
            info = self.modelRepository.loadModelInfo(modelName=modelName)
            if info == None: return None
            if 'detr' in info.tags:
                return 'detr'
            if 'yolo' in info.tags or 'yolos' in info.tags:
                return 'yolo'
            return None
        except ValueError:
            print(ValueError)
            return None

    def loadModelInfo(self, modelName: str):
        try: 
            type = self.loadModelType(modelName=modelName)
            if type == None: 
                return None
            tags = self.modelRepository.getTagsForModel(modelName=modelName)
            model = self.modelRepository.loadModel(modelName=modelName, type=type)
            self.modelRepository.loadExtractor(modelName=modelName, type=type)
            labels = list(model.config.id2label.values())
            filteredLabels = []
            for label in labels:
                if label != 'N/A':
                    filteredLabels.append(label)
            return ModelInfo(label= filteredLabels, modelname=modelName, tags=tags)
        except ValueError:
            print(ValueError)
            return None

    def generateBoundingBoxes(self, results, image) -> bytes:
        try:
            score = None
            label = None
            box = None
            for result in results:
                box = result.box
                label = result.label
                score = result.score
                draw = ImageDraw.Draw(image)
                polygonVals = (
                    box[0], box[1],
                    box[0], box[3],
                    box[2], box[3],
                    box[2], box[1]
                )
                draw.text(xy=(box[0], box[1]), text=f"{label}, {score}")
                draw.polygon(xy=polygonVals)
            imgByteArr = io.BytesIO()
            image.save(imgByteArr, format=image.format)
            response = imgByteArr.getvalue()
            return response
        except ValueError:
            print(ValueError)
            return None

    def filterResultset(self, results: list, searchedLabels: list, minScore: float, useAllLabel: bool) -> list:
        try: 
            response = []
            score = None
            label = None
            for element in results:
                score = element.score
                label = element.label
                if (useAllLabel or (label in searchedLabels)) and score >= minScore:
                    response.append(element)
            return response
        except ValueError:
            print(ValueError)
            return None

    def analyzeImage(self, image, modelName: str) -> list:
        try:
            response = []
            type = self.loadModelType(modelName=modelName)
            if type == None: 
                return None
            extractor = self.modelRepository.loadExtractor(modelName=modelName, type=type)
            model = self.modelRepository.loadModel(modelName=modelName, type=type)
            
            inputs = extractor(images=image, return_tensors="pt")
            outputs = model(**inputs)

            target_sizes = torch.tensor([image.size[::-1]])
            results = extractor.post_process(outputs, target_sizes=target_sizes)[0]

            for score, label, box in zip(results["scores"], results["labels"], results["boxes"]):
                response.append(FoundElement(
                    score= score.item(),
                    label = model.config.id2label[label.item()],
                    box= box.tolist()
                ))
            return response
        except ValueError:
            print(ValueError)
            return None