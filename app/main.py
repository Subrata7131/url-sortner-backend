import secrets
import string
from os import getenv
from urllib.parse import urlparse, urlunparse

from bson import ObjectId
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, status
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse, Response

from app.DB.Conectdb import connect_db, url_db
from app.router.authrouter import router as AUTH

connect_db()
load_dotenv()


def normalize_and_validate_url(url: str) -> str | None:
    """Adds http:// if missing using urllib and returns the valid URL, or None if invalid."""
    url = url.strip()
    if not url:
        return None

    parsed = urlparse(url if "://" in url else f"//{url}")

    scheme = parsed.scheme.lower() or "http"

    if scheme not in ("http", "https"):
        return None

    netloc = parsed.netloc
    if not netloc or " " in netloc or "." not in netloc:
        return None

    return urlunparse(parsed._replace(scheme=scheme))

def generate_secure_code(min_length=3 ,max_length=5):
    num = string.ascii_letters+string.digits
    
    length = min_length + secrets.randbelow(max_length - min_length+1)

    code ="" .join(secrets.choice(num) for _ in range(length))

    return code




app = FastAPI(title="url-sortner")

app.include_router(AUTH)

@app.get("/favicon.ico")
def favicon():
    return None

@app.get("/health")
def health():
    return{"status": "server is running.."}

@app.get("/short")
def make_short_url(url:str):
    try:
        if not url:
            raise HTTPException(detail="no Url", status_code=status.HTTP_400_BAD_REQUEST)

        valid_url= normalize_and_validate_url(url=url)
        
        if valid_url is None:
            raise HTTPException(
                status_code=400,
                detail="invalid url"
            )
            
        backend_url= getenv("BACKEND_URL")
        if not backend_url:
            raise HTTPException(status_code=500, detail='backend url missing')
        
        res = url_db.find_one({"url":url})

        if res:
            res['short_url'] = backend_url + "/"+ res["short_url"]
            return JSONResponse(res)

        short_url ={
            "_id":str(ObjectId()),
            'url':url,
            'short_url':generate_secure_code(),
        }

        res = url_db.insert_one(short_url)
        
        if not res.acknowledged:
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

        short_url["short_url"] = backend_url+'/'+short_url["short_url"]
        
        return JSONResponse(short_url)
        
    except Exception:
        return Response(
            content="Error", status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@app.get("/{short_url}")
def root(short_url: str):
    try:
        if not short_url:
            return HTMLResponse(
                """<h1 style="height:100dvh; width:100dvw; background-color:black; color:white;">Hello<h1/>"""
            )
            
        print(short_url)
    
        res = url_db.find_one({"short_url":short_url})
    
        print(res)
    
        return RedirectResponse(
            res["url"], status_code=status.HTTP_308_PERMANENT_REDIRECT
        )
        
    except Exception as err:
            print(err)
            return Response(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)