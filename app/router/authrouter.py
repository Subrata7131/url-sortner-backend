from os import environ

from dotenv import load_dotenv
from fastapi import APIRouter, Request
from fastapi.exceptions import HTTPException
from fastapi.responses import JSONResponse
from fastapi_sso.sso.google import GoogleSSO

load_dotenv()

router = APIRouter(prefix="/auth", tags=["OAUTH"])

sso = GoogleSSO(
    client_id = environ["CLIENT_ID"],
    client_secret= environ["CLIENT_SECRET"],
    redirect_uri= environ["REDIRECT_URL"],
    allow_insecure_http = True,
    
)

@router.get("/login")
async def auth_init():
    async with sso:
        return await sso.get_login_redirect()
        
    

@router.get("/callback")
async def google_callback(req:Request):
    async with sso:
        user = await sso.verify_and_process(req)

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Google Authentication failed !"
        )
        
    return JSONResponse(
        {"name": user.display_name, "dp":user.picture, "email":user.email, "first_name":user.first_name, "last_name":user.last_name}
    )
            
    