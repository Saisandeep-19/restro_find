from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends
from backend.services.comparison_service import compare_prices
from backend.services.database_comparison_service import get_platform_prices
from backend.core.database import get_db
from backend.schemas.comparison import ComparisonResult

router = APIRouter(
    prefix="/comparison",
    tags=["Comparison"],
)

@router.get("/{menu_item_id}/", response_model=list[ComparisonResult])
def compare_menu_item(menu_item_id: int, db: Session = Depends(get_db)):
    
    platform_prices = get_platform_prices(db, menu_item_id)
    
    results = compare_prices(platform_prices)
    return results