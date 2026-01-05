"""Content filtering tools for UniFi MCP Server."""

from typing import Any

from ..api.client import UniFiClient
from ..config import Settings
from ..utils import get_logger

logger = get_logger(__name__)


async def list_content_categories(
    site_id: str,
    settings: Settings,
) -> list[dict[str, Any]]:
    """List all available content filtering categories.

    Args:
        site_id: Site identifier
        settings: Application settings

    Returns:
        List of content categories with metadata
    """
    async with UniFiClient(settings) as client:
        logger.info(f"Retrieving content filtering categories for site {site_id}")

        if not client.is_authenticated:
            await client.authenticate()

        try:
            response = await client.get(
                f"/proxy/network/v2/api/site/{site_id}/content-filtering/categories"
            )
            if isinstance(response, list):
                return response
            elif isinstance(response, dict):
                return response.get("data", [])
            return []
        except Exception as e:
            logger.warning(f"Content filtering categories endpoint not available: {e}")
            return []


async def get_content_filtering_config(
    site_id: str,
    settings: Settings,
) -> dict[str, Any]:
    """Get the current content filtering configuration for a site.

    Args:
        site_id: Site identifier
        settings: Application settings

    Returns:
        Content filtering configuration dictionary
    """
    async with UniFiClient(settings) as client:
        logger.info(f"Retrieving content filtering config for site {site_id}")

        if not client.is_authenticated:
            await client.authenticate()

        try:
            response = await client.get(f"/proxy/network/v2/api/site/{site_id}/content-filtering")
            if isinstance(response, dict):
                return response
            return {"enabled": False, "profiles": [], "blocked_categories": []}
        except Exception as e:
            logger.warning(f"Content filtering config endpoint not available: {e}")
            return {"enabled": False, "profiles": [], "blocked_categories": []}


async def update_content_filtering(
    site_id: str,
    settings: Settings,
    enabled: bool | None = None,
    blocked_categories: list[str] | None = None,
    safe_search_enabled: bool | None = None,
    block_page_enabled: bool | None = None,
    confirm: bool = False,
    dry_run: bool = False,
) -> dict[str, Any]:
    """Update content filtering configuration.

    Args:
        site_id: Site identifier
        settings: Application settings
        enabled: Enable or disable content filtering
        blocked_categories: List of category names to block
        safe_search_enabled: Enable safe search enforcement
        block_page_enabled: Show block page when content is filtered
        confirm: Must be True to apply changes
        dry_run: Preview changes without applying

    Returns:
        Operation result dictionary
    """
    if not confirm and not dry_run:
        return {
            "status": "error",
            "message": "This operation requires confirm=True to execute",
        }

    async with UniFiClient(settings) as client:
        logger.info(f"Updating content filtering config for site {site_id}")

        if not client.is_authenticated:
            await client.authenticate()

        try:
            current_config = await client.get(
                f"/proxy/network/v2/api/site/{site_id}/content-filtering"
            )
            if not isinstance(current_config, dict):
                current_config = {}
        except Exception as e:
            logger.warning(f"Failed to get current config: {e}")
            current_config = {}

        update_data: dict[str, Any] = {}
        changes: dict[str, Any] = {}

        if enabled is not None:
            update_data["enabled"] = enabled
            changes["enabled"] = {"from": current_config.get("enabled"), "to": enabled}

        if blocked_categories is not None:
            update_data["blocked_categories"] = blocked_categories
            changes["blocked_categories"] = {
                "from": current_config.get("blocked_categories", []),
                "to": blocked_categories,
            }

        if safe_search_enabled is not None:
            update_data["safe_search_enabled"] = safe_search_enabled
            changes["safe_search_enabled"] = {
                "from": current_config.get("safe_search_enabled"),
                "to": safe_search_enabled,
            }

        if block_page_enabled is not None:
            update_data["block_page_enabled"] = block_page_enabled
            changes["block_page_enabled"] = {
                "from": current_config.get("block_page_enabled"),
                "to": block_page_enabled,
            }

        if dry_run:
            return {"status": "preview", "changes": changes}

        try:
            merged_config = {**current_config, **update_data}
            await client.put(
                f"/proxy/network/v2/api/site/{site_id}/content-filtering",
                json=merged_config,
            )
            return {"status": "success", "changes": changes}
        except Exception as e:
            logger.error(f"Failed to update content filtering: {e}")
            return {"status": "error", "message": str(e)}
