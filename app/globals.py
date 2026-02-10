class config:
    implementedModels = ['detr', 'yolo', 'yolos']
    allowedIamgeFormats = ['JPG', 'JPEG']
    origins = ["*"]
    maxUsedSizeGB = 1
    version = 1
    subversion = 0
    notSupportedModels = [
        "hustvl/yolos-small",
        "hustvl/yolos-base",
        "yolo_v4_tflite",
        "SamMorgan/yolo_v4_tflite"
    ]
    dopreload = True
    preLoadedModels = [
        "facebook/detr-resnet-50",
        "detr-resnet-101",
        "facebook/detr-resnet-101-dc5",
        "SalML/DETR-table-detection",
        "microsoft/table-transformer-detection"
    ]
    caching = {
        'maxAge': 0,
        'modelsMaxAge': 0
    }
    redis = {
        'host': 'localhost',
        'port': 6379
    }
