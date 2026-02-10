import base64, io
from fastapi import APIRouter, HTTPException, UploadFile, Query
from urllib.parse import unquote
from typing import List
from app.dataTransfer.ResponseObjects import  ResultResponse
from app.services.objectDetectionService import ObjectDetectionService
from app.repository.huggingfaceRepo import modelRepository
from app.globals import config
from app.dataTransfer.JsonSchemaResponses import Action, Field, JsonSchema, Reference
from PIL import Image
from fastapi_versioning import versioned_api_route


router = APIRouter(route_class=versioned_api_route(config.version, config.subversion))

service = ObjectDetectionService(repository=modelRepository())

@router.get("/")
def index():
    response = JsonSchema(
        actions=[],
        links=[
            Reference(href=f"/models", rel="models"),
            Reference(href=f"/docs", rel="documentation")
        ],
        properties={}
    )
    return response

@router.get("/models")
def listModels():
    response = []
    encoding = ''
    models = service.loadAvaliableModels()
    if models == None:
        raise HTTPException(status_code=500, detail="Could not load model")
    for element in models:
        encoding = element.modelname.replace('/', '%252F') 
        response.append(
            JsonSchema(
                links=[
                    Reference(href=f"/", rel=f"entrypoint"),
                    Reference(href=f"/models/{encoding}", rel=f"labels")
                ],
                properties=element,
                actions=[
                    Action(
                        name="analyze-image",
                        method="POST",
                        href=f"/models/{encoding}/analysis",
                        fields=[
                            Field(name="useAllLabels", info="urlParam", type="boolean", required=True),
                            Field(name="minimumScore", info="urlParam", type="float", required=True),
                            Field(name="createImage", info="urlParam", type="boolean", required=True),
                            Field(name="file", info="body", type="image/jpeg", required=True),
                            Field(name="labels", info="body", type="list[string]", required=False)
                        ]
                    )
                ]
            )
        )
    return response

@router.get("/models/{modelid}")
def getLabelsForModel(
    modelid: str
    ):
    modelidUnqoted = unquote(unquote(modelid))
    if modelid in config.notSupportedModels:
        raise HTTPException(status_code=423, detail=f"{modelid} is currently not supported")
    modelInfo = service.loadModelInfo(modelName=modelidUnqoted)
    if modelInfo == None:
        raise HTTPException(status_code=404, detail="Model not found")
    return JsonSchema(
        properties = modelInfo,
        actions=[
             Action(
                name="analyze-image",
                method="POST",
                href=f"models/{modelid}/analysis",
                fields=[
                    Field(name="useAllLabels", info="urlParam", type="boolean", required=True),
                    Field(name="minimumScore", info="urlParam", type="float", required=True),
                    Field(name="createImage", info="urlParam", type="boolean", required=True),
                    Field(name="file", info="body", type="image/jpeg", required=True),
                    Field(name="labels", info="body", type="list[string]", required=False)
                ]
            )
        ],
        links=[
            Reference(href=f"/", rel=f"entrypoint"),
            Reference(href=f"/models", rel=f"models")
        ]
    )

@router.post("/models/{modelid}/analysis")
async def analyzeImage(
    modelid: str,
    createImage: bool,
    file: UploadFile,
    useAllLabels: bool,
    minimumScore: float,
    labels: List[str] = Query(None)
    ):
    boundingBoxesImage = None
    if labels == None and not useAllLabels:
        raise HTTPException(status_code=422, detail=f"please pass labels as parameter or useAllLabels")
    unqoted = modelid
    modelid = unquote(unquote(modelid))
    if modelid in config.notSupportedModels:
        raise HTTPException(status_code=423, detail=f"{modelid} is currently not supported")
    image = await file.read()
    image = Image.open(io.BytesIO(image))
    if image.format not in config.allowedIamgeFormats:
        raise HTTPException(status_code=422, detail=f"Imageformat {image.format} is currently not supported")
    result =  service.analyzeImage(image=image, modelName=modelid)
    if result == None:
        raise HTTPException(status_code=404, detail="Model not found")
    
    result = service.filterResultset(results=result, searchedLabels=labels, minScore=minimumScore, useAllLabel=useAllLabels)
    
    if createImage:    
        boundingBoxesImage =  service.generateBoundingBoxes(image=image, results=result)
    return JsonSchema(
        properties=ResultResponse(elements=result, content= None if boundingBoxesImage == None else base64.b64encode(boundingBoxesImage)),
        actions=[
            Action(
                name="analyze-image",
                method="POST",
                href=f"models/{modelid}/analysis",
                fields=[
                    Field(name="useAllLabels", info="urlParam", type="boolean", required=True),
                    Field(name="minimumScore", info="urlParam", type="float", required=True),
                    Field(name="createImage", info="urlParam", type="boolean", required=True),
                    Field(name="file", info="body", type="image/jpeg", required=True),
                    Field(name="labels", info="body", type="list[string]", required=False)
                ]
            )
        ],
        links=[
            Reference(href=f"/", rel=f"entrypoint"),
            Reference(href=f"/models", rel=f"models"),
            Reference(href=f"/models/{unqoted}", rel=f"labels")
        ]
    )
        
