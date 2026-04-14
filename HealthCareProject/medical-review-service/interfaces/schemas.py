from pydantic import BaseModel

class ReviewSubmitReq(BaseModel):
    user_id: str
    rating: int
    comment: str

class ReviewResp(BaseModel):
    id: str
    product_id: str
    user_id: str
    rating: int
    comment: str
    
    class Config:
        from_attributes = True
