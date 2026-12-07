from importlib import import_module, util
from fastapi import APIRouter

router = APIRouter()
# Each independently delivered workspace module is mounted when installed.
for feature in ('calendar', 'notifications', 'reports', 'organization', 'settings'):
    module = f'{__name__}.{feature}'
    if util.find_spec(module) is not None:
        router.include_router(import_module(module).router, prefix=f'/{feature}', tags=[feature])
