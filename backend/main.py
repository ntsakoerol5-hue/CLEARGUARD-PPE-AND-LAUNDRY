import os, secrets, hashlib, hmac, json
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from urllib.parse import urlencode
import httpx
from fastapi import FastAPI, Depends, HTTPException, Request, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from passlib.context import CryptContext
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import create_engine, String, Integer, DateTime, Numeric, Text, ForeignKey, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker, Session

APP_NAME="Nqobile Lusito Services API"
DATABASE_URL=os.getenv("DATABASE_URL","sqlite:///./nqobile.db")
connect_args={"check_same_thread":False} if DATABASE_URL.startswith("sqlite") else {}
engine=create_engine(DATABASE_URL,connect_args=connect_args,pool_pre_ping=True)
SessionLocal=sessionmaker(bind=engine,autoflush=False,expire_on_commit=False)
class Base(DeclarativeBase): pass
class Admin(Base):
    __tablename__="admins"
    id:Mapped[int]=mapped_column(Integer,primary_key=True)
    email:Mapped[str]=mapped_column(String(255),unique=True,index=True)
    password_hash:Mapped[str]=mapped_column(String(255))
    created_at:Mapped[datetime]=mapped_column(DateTime,default=lambda:datetime.now(timezone.utc))
class Order(Base):
    __tablename__="orders"
    id:Mapped[int]=mapped_column(Integer,primary_key=True)
    reference:Mapped[str]=mapped_column(String(32),unique=True,index=True)
    customer_name:Mapped[str]=mapped_column(String(160))
    email:Mapped[str]=mapped_column(String(255))
    phone:Mapped[str]=mapped_column(String(40))
    company:Mapped[str]=mapped_column(String(180),default="")
    delivery_address:Mapped[str]=mapped_column(Text,default="")
    items_json:Mapped[str]=mapped_column(Text)
    amount:Mapped[Decimal]=mapped_column(Numeric(12,2))
    status:Mapped[str]=mapped_column(String(30),default="pending")
    payment_id:Mapped[str]=mapped_column(String(100),default="")
    created_at:Mapped[datetime]=mapped_column(DateTime,default=lambda:datetime.now(timezone.utc))
class Enquiry(Base):
    __tablename__="enquiries"
    id:Mapped[int]=mapped_column(Integer,primary_key=True)
    kind:Mapped[str]=mapped_column(String(40))
    name:Mapped[str]=mapped_column(String(160))
    email:Mapped[str]=mapped_column(String(255),default="")
    phone:Mapped[str]=mapped_column(String(40))
    company:Mapped[str]=mapped_column(String(180),default="")
    details:Mapped[str]=mapped_column(Text)
    created_at:Mapped[datetime]=mapped_column(DateTime,default=lambda:datetime.now(timezone.utc))
Base.metadata.create_all(engine)
pwd=CryptContext(schemes=["bcrypt"],deprecated="auto")
oauth=OAuth2PasswordBearer(tokenUrl="/api/admin/login")
SECRET=os.getenv("JWT_SECRET","")
if not SECRET: print("WARNING: Set a strong JWT_SECRET environment variable before deployment.")
ALGORITHM="HS256"
app=FastAPI(title=APP_NAME,version="1.0.0")
origins=[x.strip() for x in os.getenv("CORS_ORIGINS","").split(",") if x.strip()]
app.add_middleware(CORSMiddleware,allow_origins=origins or ["http://localhost:8000"],allow_credentials=True,allow_methods=["GET","POST","OPTIONS"],allow_headers=["Authorization","Content-Type"])
def db():
    s=SessionLocal()
    try: yield s
    finally: s.close()
def token_for(admin):
    return jwt.encode({"sub":str(admin.id),"exp":datetime.now(timezone.utc)+timedelta(hours=8)},SECRET,algorithm=ALGORITHM)
def current_admin(token:str=Depends(oauth),s:Session=Depends(db)):
    try: aid=int(jwt.decode(token,SECRET,algorithms=[ALGORITHM])["sub"])
    except (JWTError,ValueError,KeyError): raise HTTPException(401,"Invalid or expired login")
    admin=s.get(Admin,aid)
    if not admin: raise HTTPException(401,"Administrator not found")
    return admin
class Login(BaseModel):
    email:EmailStr
    password:str
class Item(BaseModel):
    sku:str=Field(min_length=1,max_length=60)
    name:str=Field(min_length=1,max_length=180)
    quantity:int=Field(ge=1,le=10000)
    unit_price:Decimal=Field(gt=0,le=Decimal("1000000"))
class Checkout(BaseModel):
    customer_name:str=Field(min_length=2,max_length=160)
    email:EmailStr
    phone:str=Field(min_length=7,max_length=40)
    company:str=""
    delivery_address:str=Field(min_length=5,max_length=500)
    items:list[Item]=Field(min_length=1,max_length=50)
class EnquiryIn(BaseModel):
    kind:str=Field(pattern="^(quotation|laundry|procurement|general)$")
    name:str=Field(min_length=2,max_length=160)
    email:EmailStr|None=None
    phone:str=Field(min_length=7,max_length=40)
    company:str=""
    details:str=Field(min_length=5,max_length=5000)
@app.get("/api/health")
def health(): return {"status":"ok","service":APP_NAME}
@app.post("/api/admin/login")
def login(data:Login,s:Session=Depends(db)):
    admin=s.scalar(select(Admin).where(Admin.email==data.email.lower()))
    if not admin or not pwd.verify(data.password,admin.password_hash): raise HTTPException(401,"Incorrect email or password")
    return {"access_token":token_for(admin),"token_type":"bearer","expires_in":28800}
@app.get("/api/admin/me")
def me(admin:Admin=Depends(current_admin)): return {"id":admin.id,"email":admin.email}
@app.get("/api/admin/orders")
def orders(admin:Admin=Depends(current_admin),s:Session=Depends(db)):
    rows=s.scalars(select(Order).order_by(Order.created_at.desc()).limit(250)).all()
    return [{"id":o.id,"reference":o.reference,"customer":o.customer_name,"email":o.email,"phone":o.phone,"company":o.company,"amount":str(o.amount),"status":o.status,"created_at":o.created_at.isoformat(),"items":json.loads(o.items_json)} for o in rows]
@app.get("/api/admin/enquiries")
def enquiries(admin:Admin=Depends(current_admin),s:Session=Depends(db)):
    rows=s.scalars(select(Enquiry).order_by(Enquiry.created_at.desc()).limit(250)).all()
    return [{"id":e.id,"kind":e.kind,"name":e.name,"email":e.email,"phone":e.phone,"company":e.company,"details":e.details,"created_at":e.created_at.isoformat()} for e in rows]
@app.post("/api/enquiries",status_code=201)
def create_enquiry(data:EnquiryIn,s:Session=Depends(db)):
    e=Enquiry(kind=data.kind,name=data.name,email=str(data.email or ""),phone=data.phone,company=data.company,details=data.details)
    s.add(e);s.commit();s.refresh(e)
    return {"id":e.id,"message":"Enquiry received. Our team will contact you."}
@app.post("/api/orders/checkout")
async def checkout(data:Checkout,s:Session=Depends(db)):
    merchant=os.getenv("PAYFAST_MERCHANT_ID","")
    if not merchant: raise HTTPException(503,"Online payments are not activated yet. Please request a quotation.")
    total=sum((i.unit_price*i.quantity for i in data.items),Decimal("0.00")).quantize(Decimal("0.01"))
    if total<=0: raise HTTPException(400,"Invalid order total")
    ref="NLS-"+secrets.token_hex(6).upper()
    order=Order(reference=ref,customer_name=data.customer_name,email=str(data.email),phone=data.phone,company=data.company,delivery_address=data.delivery_address,items_json=json.dumps([i.model_dump(mode="json") for i in data.items]),amount=total,status="awaiting_payment")
    s.add(order);s.commit()
    base=os.getenv("PAYFAST_BASE_URL","https://www.payfast.co.za/eng/process")
    payload={"merchant_id":merchant,"merchant_key":os.getenv("PAYFAST_MERCHANT_KEY",""),"return_url":os.getenv("PAYFAST_RETURN_URL",""),"cancel_url":os.getenv("PAYFAST_CANCEL_URL",""),"notify_url":os.getenv("PAYFAST_NOTIFY_URL",""),"name_first":data.customer_name[:100],"email_address":str(data.email),"m_payment_id":ref,"amount":f"{total:.2f}","item_name":f"Nqobile Lusito order {ref}"}
    payload={k:v for k,v in payload.items() if v}
    return {"reference":ref,"amount":f"{total:.2f}","payment_url":base+"?"+urlencode(payload)}
@app.post("/api/payments/payfast/notify")
async def payfast_notify(request:Request,s:Session=Depends(db)):
    form=dict(await request.form())
    ref=form.get("m_payment_id","")
    order=s.scalar(select(Order).where(Order.reference==ref))
    if not order: raise HTTPException(404,"Order not found")
    if form.get("merchant_id")!=os.getenv("PAYFAST_MERCHANT_ID"): raise HTTPException(400,"Merchant mismatch")
    try: paid=Decimal(form.get("amount_gross","0")).quantize(Decimal("0.01"))
    except Exception: raise HTTPException(400,"Invalid amount")
    if paid!=order.amount: raise HTTPException(400,"Amount mismatch")
    # Confirm the ITN with PayFast's validation endpoint before changing order status.
    validation_url=os.getenv("PAYFAST_VALIDATE_URL","https://www.payfast.co.za/eng/query/validate")
    async with httpx.AsyncClient(timeout=15) as client:
        response=await client.post(validation_url,data=form)
    if response.text.strip()!="VALID": raise HTTPException(400,"PayFast could not validate this notification")
    if form.get("payment_status")=="COMPLETE":
        order.status="paid";order.payment_id=form.get("pf_payment_id","");s.commit()
    return {"received":True}
@app.patch("/api/admin/orders/{order_id}/status")
def set_order_status(order_id:int,status:str,admin:Admin=Depends(current_admin),s:Session=Depends(db)):
    if status not in {"processing","fulfilled","cancelled","refunded"}: raise HTTPException(400,"Unsupported status")
    order=s.get(Order,order_id)
    if not order: raise HTTPException(404,"Order not found")
    order.status=status;s.commit()
    return {"id":order.id,"status":order.status}
