from fastapi import APIRouter,HTTPException, status
from app.core.security import verify_password, get_password_hash, create_access_token
from app.core.database import setup_django
from app.schemas.schemas import UserRegister, UserLogin,TokenResponse
from asgiref.sync import sync_to_async

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register", response_model=TokenResponse, status_code=201)
async def register(payload: UserRegister):
    setup_django()
    from app.models.django_models import User

    exists= await sync_to_async(
        User.objects.filter(email=payload.email).exists
    )()
    if exists:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered",
        )
    user =await sync_to_async(User.objects.create)(
        email=payload.email,
        full_name=payload.full_name,
        hashed_password=get_password_hash(payload.password),
    )

    token = create_access_token({"sub":str(user.id), "email":user.email})
    return{
        "access_token": token,
        "token_type": "bearer",
        "user": {"id": user.id, "email": user.email,"full_name": user.full_name},
    }

# @router.post("/login",response_model=TokenResponse)
# async def login(payload:UserLogin):


    setup_django()
    from app.models.django_models import User

    try:
        user= User.objects.get(email=payload.email)
    except User.DoesNotExist:
        raise HTTPException(status_code=401,detail="Invalid credentials")
    
    if not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    if not user.is_active:
        raise HTTPException(status_code=403,detail="Account deactivated")
    
    token= create_access_token({"sub":str(user.id),"email":user.email})
    return{
        "access_token": token,
        "token_type": "bearer",
        "user":{"id":user.id,"email":user.email,"full_name": user.full_name},
    }

@router.post("/login", response_model=TokenResponse)
async def login(payload: UserLogin):
    setup_django()
    from app.models.django_models import User

    try:
        user = await sync_to_async(User.objects.get)(email=payload.email)
    except User.DoesNotExist:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    password_ok = await sync_to_async(verify_password)(
        payload.password,
        user.hashed_password,
    )

    if not password_ok:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account deactivated")

    token = create_access_token(
        {"sub": str(user.id), "email": user.email}
    )

    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "email": user.email,
            "full_name": user.full_name,
        },
    }