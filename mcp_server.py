from typing import List, Dict, Any
from fastmcp import FastMCP
from core_service import (
    USERS_DB,
    list_promotions_for_user,
    get_promotion_by_id,
    approve_promotion_by_id,
)

mcp = FastMCP("RetailPromotionAssistant")

# Simulated active session context (e.g., alice_analyst from tenant_a)
ACTIVE_SESSION_USER = USERS_DB["alice_analyst"]


@mcp.tool()
def list_promotions() -> List[Dict[str, Any]]:
    """List all retail promotions visible to the current user's tenant."""
    return list_promotions_for_user(ACTIVE_SESSION_USER)


@mcp.tool()
def get_promotion(promo_id: str) -> Dict[str, Any]:
    """Fetch detailed information for a specific promotion ID."""
    promo = get_promotion_by_id(ACTIVE_SESSION_USER, promo_id)
    if not promo:
        return {"error": "Promotion not found"}
    return promo


@mcp.tool()
def approve_promotion(promo_id: str) -> Dict[str, Any]:
    """Approve a draft promotion so it goes live in stores."""
    promo = approve_promotion_by_id(ACTIVE_SESSION_USER, promo_id)
    if not promo:
        return {"error": "Promotion not found"}
    return promo


if __name__ == "__main__":
    mcp.run()