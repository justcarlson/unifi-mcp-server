"""Content filtering models for UniFi MCP Server."""

from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class ContentCategory(str, Enum):
    """Content filtering category types (117 categories from UniFi API)."""

    FAMILY = "FAMILY"
    ADVERTISEMENT = "ADVERTISEMENT"
    ADULT = "ADULT"
    ALCOHOL = "ALCOHOL"
    ANONYMIZERS = "ANONYMIZERS"
    APIS = "APIS"
    ART = "ART"
    ARTIFICIAL_INTELLIGENCE = "ARTIFICIAL_INTELLIGENCE"
    ARTS_AND_CRAFTS = "ARTS_AND_CRAFTS"
    ASTROLOGY = "ASTROLOGY"
    AUCTIONS_AND_MARKETPLACES = "AUCTIONS_AND_MARKETPLACES"
    AUDIO_STREAMING = "AUDIO_STREAMING"
    BODY_ART = "BODY_ART"
    BOTNETS = "BOTNETS"
    BUSINESS = "BUSINESS"
    CARTOONS_AND_ANIME = "CARTOONS_AND_ANIME"
    CHAT = "CHAT"
    CHILD_ABUSE = "CHILD_ABUSE"
    CIPA = "CIPA"
    CLOTHING = "CLOTHING"
    COMIC_BOOKS = "COMIC_BOOKS"
    COUNTERFEIT_BRANDS = "COUNTERFEIT_BRANDS"
    COUPONS = "COUPONS"
    CRYPTOCURRENCY = "CRYPTOCURRENCY"
    CRYPTOMINING = "CRYPTOMINING"
    DATING_AND_RELATIONSHIPS = "DATING_AND_RELATIONSHIPS"
    DECEPTIVE_ADS = "DECEPTIVE_ADS"
    DGA_DOMAINS = "DGA_DOMAINS"
    DIGITAL_POSTCARDS = "DIGITAL_POSTCARDS"
    DIGITAL_SAFETY = "DIGITAL_SAFETY"
    DNS_TUNNELING = "DNS_TUNNELING"
    DRUGS = "DRUGS"
    ECOMMERCE = "ECOMMERCE"
    ECONOMY_AND_FINANCE = "ECONOMY_AND_FINANCE"
    EDUCATION = "EDUCATION"
    EDUCATIONAL_INSTITUTIONS = "EDUCATIONAL_INSTITUTIONS"
    EMPTY_DOMAINS = "EMPTY_DOMAINS"
    ENTERTAINMENT = "ENTERTAINMENT"
    FASHION = "FASHION"
    FILE_SHARING = "FILE_SHARING"
    FINE_ARTS = "FINE_ARTS"
    FOOD_AND_DRINK = "FOOD_AND_DRINK"
    FORUMS = "FORUMS"
    GAMBLING = "GAMBLING"
    GAMING = "GAMING"
    GOVERNMENT = "GOVERNMENT"
    HACKING = "HACKING"
    HATE_SPEECH_AND_EXTREMISM = "HATE_SPEECH_AND_EXTREMISM"
    HEALTH_AND_FITNESS = "HEALTH_AND_FITNESS"
    HOBBIES_AND_INTERESTS = "HOBBIES_AND_INTERESTS"
    HOME_AND_GARDEN = "HOME_AND_GARDEN"
    HOME_VIDEO = "HOME_VIDEO"
    HUMOR = "HUMOR"
    INSTANT_MESSENGERS = "INSTANT_MESSENGERS"
    INTERNET_CALLING_AND_VOIP = "INTERNET_CALLING_AND_VOIP"
    IT_SERVICES = "IT_SERVICES"
    JOB_SEARCH_AND_CAREERS = "JOB_SEARCH_AND_CAREERS"
    LIFESTYLE = "LIFESTYLE"
    LINGERIE_AND_BIKINI = "LINGERIE_AND_BIKINI"
    LOGIN_SCREENS = "LOGIN_SCREENS"
    MAGAZINES = "MAGAZINES"
    MALWARE = "MALWARE"
    MEDIA_AND_FILE_HOSTING = "MEDIA_AND_FILE_HOSTING"
    MESSAGING = "MESSAGING"
    MISCELLANEOUS = "MISCELLANEOUS"
    MOVIES = "MOVIES"
    MUSIC = "MUSIC"
    NEWLY_DISCOVERED_DOMAINS = "NEWLY_DISCOVERED_DOMAINS"
    NEWLY_REGISTERED_DOMAINS = "NEWLY_REGISTERED_DOMAINS"
    NEWS_AND_MEDIA = "NEWS_AND_MEDIA"
    NUDITY = "NUDITY"
    PARANORMAL = "PARANORMAL"
    PARENTING = "PARENTING"
    PARKED_DOMAINS = "PARKED_DOMAINS"
    PEER_TO_PEER = "PEER_TO_PEER"
    BLOGS = "BLOGS"
    PETS = "PETS"
    PHISHING = "PHISHING"
    PHOTO_SHARING = "PHOTO_SHARING"
    PHOTOGRAPHY = "PHOTOGRAPHY"
    POLITICS = "POLITICS"
    PORNOGRAPHY = "PORNOGRAPHY"
    PORTALS = "PORTALS"
    PRIVATE_IP_ADDRESSES = "PRIVATE_IP_ADDRESSES"
    PROFANITY = "PROFANITY"
    PROFESSIONAL_NETWORKING = "PROFESSIONAL_NETWORKING"
    QUESTIONABLE_ACTIVITIES = "QUESTIONABLE_ACTIVITIES"
    RADIO = "RADIO"
    REAL_ESTATE = "REAL_ESTATE"
    REDIRECTORS = "REDIRECTORS"
    RELIGION = "RELIGION"
    SAFE_FOR_KIDS = "SAFE_FOR_KIDS"
    SCIENCE = "SCIENCE"
    SEARCH_ENGINES = "SEARCH_ENGINES"
    SEX_EDUCATION = "SEX_EDUCATION"
    SEXUALITY = "SEXUALITY"
    SHOPPING = "SHOPPING"
    SOCIAL_NETWORKS = "SOCIAL_NETWORKS"
    SPACE_AND_ASTRONOMY = "SPACE_AND_ASTRONOMY"
    SPAM = "SPAM"
    SPORTS = "SPORTS"
    SPYWARE = "SPYWARE"
    SWIMSUITS = "SWIMSUITS"
    TECHNOLOGY = "TECHNOLOGY"
    TELEVISION = "TELEVISION"
    TOBACCO = "TOBACCO"
    TRANSLATORS = "TRANSLATORS"
    TRAVEL = "TRAVEL"
    UNREACHABLE_DOMAINS = "UNREACHABLE_DOMAINS"
    UNRELIABLE_INFORMATION = "UNRELIABLE_INFORMATION"
    VEHICLES = "VEHICLES"
    VIDEO_STREAMING = "VIDEO_STREAMING"
    VIOLENCE = "VIOLENCE"
    WEAPONS = "WEAPONS"
    WEATHER = "WEATHER"
    WEBMAIL = "WEBMAIL"


class ContentFilteringAction(str, Enum):
    """Content filtering action types."""

    ALLOW = "ALLOW"
    BLOCK = "BLOCK"


class BlockedCategory(BaseModel):
    """Individual blocked category configuration."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    category: ContentCategory = Field(..., description="Content category to block")
    enabled: bool = Field(True, description="Whether blocking is enabled")


class ContentFilteringProfile(BaseModel):
    """Content filtering profile with blocked categories."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    id: str = Field(..., alias="_id", description="Profile ID")
    name: str = Field(..., description="Profile name")
    description: str | None = Field(None, description="Profile description")
    enabled: bool = Field(True, description="Whether profile is enabled")
    blocked_categories: list[BlockedCategory] = Field(
        default_factory=list, description="List of blocked categories"
    )
    network_ids: list[str] = Field(
        default_factory=list, description="Network IDs this profile applies to"
    )


class ContentFilteringConfig(BaseModel):
    """Site-wide content filtering configuration."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    enabled: bool = Field(..., description="Whether content filtering is enabled")
    block_page_enabled: bool = Field(False, description="Show block page on filter")
    safe_search_enabled: bool = Field(False, description="Enforce safe search")
    profiles: list[ContentFilteringProfile] = Field(
        default_factory=list, description="Content filtering profiles"
    )
    blocked_categories: list[str] = Field(
        default_factory=list, description="Global blocked category names"
    )
    block_page_url: str | None = Field(None, description="Custom block page URL")
    block_page_message: str | None = Field(None, description="Block page message")


class ContentFilteringUpdate(BaseModel):
    """Update model for content filtering configuration."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    enabled: bool | None = Field(None, description="Whether content filtering is enabled")
    blocked_categories: list[str] | None = Field(None, description="Blocked category names")
    safe_search_enabled: bool | None = Field(None, description="Enforce safe search")
    block_page_enabled: bool | None = Field(None, description="Show block page")
    block_page_url: str | None = Field(None, description="Custom block page URL")
    block_page_message: str | None = Field(None, description="Block page message")


class ContentCategoryInfo(BaseModel):
    """Metadata about a content filtering category."""

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    category: str = Field(..., description="Category identifier")
    name: str = Field(..., description="Human-readable category name")
    description: str | None = Field(None, description="Category description")
    risk_level: str | None = Field(None, description="Risk level (LOW, MEDIUM, HIGH)")
