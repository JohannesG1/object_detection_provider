# Object Detection Provider

A self-hosted REST service for object detection with open models from Hugging Face (DETR and YOLOS). A client uploads an image, chooses the labels it is interested in and a minimum confidence, and receives the matching detections, optionally drawn onto the image. Inference runs locally with PyTorch.

Built as part of my bachelor's thesis.

![Request flow: a client sends a JPEG image with wanted labels and a minimum score. The service discovers DETR and YOLOS models on the Hugging Face Hub, keeps them warm through preloading and a shared Redis cache, runs inference locally with PyTorch, filters the result by label and score and returns detections together with links and actions through a versioned JSON API.](docs/detection-flow.svg)

## Design

- **Local inference.** Models are downloaded from the Hugging Face Hub once and run on the server, so images are not sent to an external service. ([huggingfaceRepo.py](app/repository/huggingfaceRepo.py), [objectDetectionService.py](app/services/objectDetectionService.py))
- **Model discovery.** `GET /models` queries the Hub for object-detection models, keeps the supported architectures (DETR, YOLOS), skips known incompatible ones and shows which models are already cached. Any listed model can be used by name.
- **Preloading and shared cache.** A configured set of models is loaded at startup. Loaded models and feature extractors are stored in Redis so that several instances can reuse them; if Redis is unavailable, the service loads models on demand instead of failing. ([globals.py](app/globals.py), [RedisConnection.py](app/repository/RedisConnection.py))
- **Result filtering.** Raw detections are reduced to the requested labels above a minimum score. On request, the service draws the boxes with label and score onto the image and returns it as Base64.
- **Table detection.** Besides general detectors, `microsoft/table-transformer-detection` and `SalML/DETR-table-detection` are preloaded for finding tables in document images.
- **Hypermedia responses.** Every response contains `links` to related resources and `actions` that describe method, URL and fields of the next possible call, starting from the entry point `/`. A client only needs to know the entry point. ([JsonSchemaResponses.py](app/dataTransfer/JsonSchemaResponses.py), [modelRouter.py](app/routers/modelRouter.py))
- **Versioning and HTTP behaviour.** Routes are versioned (`/v1.0/...`), GET responses can be cached with `Cache-Control` and `Age` headers, every response carries an `X-Process-Time` header, and CORS is configurable. ([main.py](app/main.py))

## API

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/v1.0/` | Entry point with links to models and docs |
| `GET` | `/v1.0/models` | Supported models with cache status and the `analyze-image` action |
| `GET` | `/v1.0/models/{model}` | Labels and tags of one model |
| `POST` | `/v1.0/models/{model}/analysis` | Detect objects in an uploaded JPEG |

Model IDs contain a slash and are passed double-encoded, for example `facebook%252Fdetr-resnet-50`.

```bash
curl -X POST \
  "http://localhost:8000/v1.0/models/facebook%252Fdetr-resnet-50/analysis?useAllLabels=false&labels=person&labels=car&minimumScore=0.9&createImage=false" \
  -F "file=@street.jpg"
```

Shortened, illustrative response:

```json
{
  "links": [
    {"href": "/", "rel": "entrypoint"},
    {"href": "/models", "rel": "models"}
  ],
  "actions": [
    {"name": "analyze-image", "method": "POST", "href": "models/.../analysis",
     "fields": [{"name": "minimumScore", "info": "urlParam", "type": "float", "required": true}]}
  ],
  "properties": {
    "elements": [
      {"score": 0.998, "label": "person", "box": [12.3, 40.1, 210.7, 388.0]},
      {"score": 0.951, "label": "car", "box": [230.0, 120.5, 610.2, 330.8]}
    ],
    "content": null
  }
}
```

With `createImage=true`, `content` holds the annotated image as Base64.

## Running

```bash
docker build -t object-detection-provider .
docker run -p 8000:8000 object-detection-provider
```

Redis is optional and expected at `localhost:6379` ([globals.py](app/globals.py)). Interactive API docs are served per version, for example at `http://localhost:8000/v1.0/docs`. The first start downloads the preloaded models and therefore takes a while.

## Status and known limitations

This is a thesis prototype from a few years ago and has not been maintained since. Before using the ideas in production, I would change the following:

- **Dependencies:** Python 3.8 and unpinned packages. `DetrFeatureExtractor`, `post_process` and `huggingface_hub.ModelFilter` are deprecated or removed in current releases; the code needs `AutoImageProcessor` and `post_process_object_detection`.
- **GPU:** The service detects CUDA but does not move models to the GPU yet.
- **Loading:** `force_download=True` downloads a model again whenever it is not in the cache.
- **Cache security:** Models are stored in Redis with `pickle`, which is only safe with a trusted, private Redis instance.
- **API details:** CORS allows every origin with credentials; links in responses omit the version prefix; only JPEG is accepted.
- **Error handling and tests:** Most errors are caught only as `ValueError`, and the tests need network access to the Hugging Face Hub.
