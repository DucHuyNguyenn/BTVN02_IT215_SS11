from fastapi import FastAPI,status,HTTPException,Depends,Request
from sqlalchemy import create_engine,Column,Integer,String,Double,text
from sqlalchemy.orm import declarative_base,sessionmaker,Session
from pydantic import BaseModel,Field
from datetime import datetime
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
DATABASE_URL = "mysql+pymysql://root:Huy2110*@localhost:3306/fastapi_db"
engine = create_engine(DATABASE_URL)
SesionLocal = sessionmaker(bind=engine,autoflush=False,autocommit = False)

def get_db():
    db = SesionLocal()
    try: 
        yield db
    finally:
        db.close()

Base = declarative_base()

# table
class SmartHomePlansModal(Base):
    __tablename__ = "smart_home_plans"
    id = Column(Integer,primary_key=True,autoincrement=True,index=True)
    plan_code = Column(String(50),nullable=True,unique=True)
    plan_name = Column(String(255),nullable=True)
    device_quantity = Column(Integer,nullable=True)
    price = Column(Double,nullable=True)

Base.metadata.create_all(bind = engine)


# pydantic Model
class SmartHomePlansCreat(BaseModel):
    plan_code:str = Field(...,min_length=3)
    plan_name:str = Field(...,min_length=3)
    device_quantity:int = Field(...,gt = 0)
    price:float = Field(...,gt=0)


def respone_model(status_code,message,error = None,data = None ,path = ""):
    return{
        "statusCode":status_code,
        "message":message,
        "error":error,
        "data":data,
        "path":path,
        "timestamp":datetime.now().isoformat()
    }
def jsonrespone(status_code,message,error = None,data = None ,path = ""):
    return JSONResponse(
        status_code=status_code,
        content=respone_model(status_code,message,error,data,path)  
    )
app = FastAPI()

@app.get("/health")
def get_health():
    return{
        "message":"API is running" 
    }
@app.get("/connection",status_code=status.HTTP_200_OK)
def get_connection(db:Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return{
        "message":"DATA BASE IS RUNNIG"
    }
# POST

@app.post("/smart_home_plans")
def post_smart_home_plans(home:SmartHomePlansCreat,request:Request,db:Session = Depends(get_db)):
    try:
        homes = SmartHomePlansModal(
            plan_code = home.plan_code,
            plan_name = home.plan_name,
            device_quantity = home.device_quantity,
            price = home.price
        )
        db.add(homes)
        db.commit()
        db.refresh(homes)
        data = {
            "plan_code":homes.plan_code,
            "plan_name":homes.plan_name,
            "device_quantity":homes.device_quantity,
            "price":homes.price
        }
        return jsonrespone(201,"Creat Done",None,data,request.url.path)
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="ID Duplicate"
        )

@app.get("/smart-home-plans",status_code=status.HTTP_200_OK)
def get_all(request:Request,db:Session = Depends(get_db)):
    slot = db.query(SmartHomePlansModal).all()
    data = []

    for park in slot:
        data.append({
            
            "plan_code": park.plan_code,
            "plan_name": park.plan_name,
            "device_quantity": park.device_quantity,
            "price": park.price
        })

    return jsonrespone(
        200,
        "Lấy danh sách vị trí đỗ xe thành công",
        None,
        data,
        str(request.url.path)
    )

@app.get("/smart_home_plans/{home_id}")
def get_home_id(home_id:int,request:Request,db:Session = Depends(get_db)):
    result = db.query(SmartHomePlansModal).filter(SmartHomePlansModal.id == home_id).first()
    if result :
        return jsonrespone(200,"Tim ra home roi",None,result,str(request.url.path))
    else:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Home Not Found"
        )