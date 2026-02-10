from fastapi import FastAPI, Request, Response
from app.routers import modelRouter
from fastapi.middleware.cors import CORSMiddleware
from fastapi_versioning import VersionedFastAPI
from app.globals import config
import time


app = FastAPI(title='ObjectDetectionServing')

requestCache = {}
app.include_router(router=modelRouter.router)


app = VersionedFastAPI(app, version_format="v{major}.{minor}", prefix_format="/v{major}.{minor}")


@app.middleware("http")
async def add_cache_headers(request: Request, call_next):
    path = request.scope['path']
    method = request.scope['method']
    maxAge = config.caching['maxAge']
    modelsmaxAge = config.caching['modelsMaxAge']
    if method != 'GET': 
        return await call_next(request)

    if path in requestCache:
        loadedContent = requestCache[path]
        headers = loadedContent['headers']
        delta = int(time.time()) - int(loadedContent['created'])
        maxAgeForPath = loadedContent['maxAge']
        if delta < maxAgeForPath:
            headers['Age'] = str(delta)
            return Response(
                content=loadedContent['body'],
                status_code=loadedContent['status_code'], 
                headers=headers, 
                media_type="application/json"
                )
        else:
            requestCache.pop(path, None)

    response = await call_next(request)
    if response.status_code >= 400:
        return response
    response_body = b""
    async for chunk in response.body_iterator:
        response_body += chunk

    headers = dict(response.headers)
    
    
    if path == f'/v{config.version}.{config.subversion}/models':
        maxAgeForPath = 30
    else:
        maxAgeForPath = maxAge
    headers['cache-control'] = f"max-age={maxAgeForPath}"
    headers['Age'] = '0'
    cacheElem = dict({
        'maxAge': maxAgeForPath,
        'created': str(int(time.time())),
        'body': response_body.decode(),
        'status_code': response.status_code,
        'headers': headers
    })
    requestCache[path] = cacheElem
    return Response(content=response_body, status_code=response.status_code, 
        headers=headers, media_type=response.media_type)

@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response

app.add_middleware(
    CORSMiddleware,
    allow_origins=config.origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)