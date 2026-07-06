from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class MenuCategories(BaseModel):
    name: str
    image_url: Optional[str]=None
    display_order: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadMenuCategories(BaseModel):
    name: str
    image_url: Optional[str]=None
    display_order: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class MenuProducts(BaseModel):
    category_id: Optional[Union[int, float]]=None
    name: str
    description: Optional[str]=None
    base_price: float
    image_url: Optional[str]=None
    is_available: Optional[Union[int, float]]=None
    is_featured: Optional[Union[int, float]]=None
    discount_percent: Optional[Union[int, float]]=None
    avg_rating: Optional[float]=None
    variants_json: Optional[str]=None
    toppings_json: Optional[str]=None
    tags_json: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadMenuProducts(BaseModel):
    category_id: Optional[Union[int, float]]=None
    name: str
    description: Optional[str]=None
    base_price: float
    image_url: Optional[str]=None
    is_available: Optional[Union[int, float]]=None
    is_featured: Optional[Union[int, float]]=None
    discount_percent: Optional[Union[int, float]]=None
    avg_rating: Optional[float]=None
    variants_json: Optional[str]=None
    toppings_json: Optional[str]=None
    tags_json: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ProductReviews(BaseModel):
    user_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    rating: int
    comment: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadProductReviews(BaseModel):
    user_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    rating: int
    comment: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PromoBanners(BaseModel):
    image_url: str
    link_url: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    display_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadPromoBanners(BaseModel):
    image_url: str
    link_url: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    display_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PromoCoupons(BaseModel):
    code: str
    type: str
    discount_amount: float
    min_order_amount: Optional[float]=None
    valid_from_dt: Any
    valid_until_dt: Any
    is_active: Optional[Union[int, float]]=None
    usage_limit: Optional[Union[int, float]]=None
    used_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadPromoCoupons(BaseModel):
    code: str
    type: str
    discount_amount: float
    min_order_amount: Optional[float]=None
    valid_from_dt: Any
    valid_until_dt: Any
    is_active: Optional[Union[int, float]]=None
    usage_limit: Optional[Union[int, float]]=None
    used_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PurchaseOrderItems(BaseModel):
    purchase_order_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    product_name_snapshot: Optional[str]=None
    variant_name: Optional[str]=None
    toppings_json: Optional[str]=None
    quantity: int
    unit_price: float
    created_at_dt: Optional[Any]=None


class ReadPurchaseOrderItems(BaseModel):
    purchase_order_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    product_name_snapshot: Optional[str]=None
    variant_name: Optional[str]=None
    toppings_json: Optional[str]=None
    quantity: int
    unit_price: float
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PurchaseOrders(BaseModel):
    user_id: Optional[Union[int, float]]=None
    status: Optional[str]=None
    subtotal: float
    discount_amount: Optional[float]=None
    delivery_fee: Optional[float]=None
    total_amount: float
    coupon_code: Optional[str]=None
    delivery_address_json: Optional[str]=None
    payment_method: Optional[str]=None
    payment_status: Optional[str]=None
    razorpay_order_id: Optional[str]=None
    estimated_delivery_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadPurchaseOrders(BaseModel):
    user_id: Optional[Union[int, float]]=None
    status: Optional[str]=None
    subtotal: float
    discount_amount: Optional[float]=None
    delivery_fee: Optional[float]=None
    total_amount: float
    coupon_code: Optional[str]=None
    delivery_address_json: Optional[str]=None
    payment_method: Optional[str]=None
    payment_status: Optional[str]=None
    razorpay_order_id: Optional[str]=None
    estimated_delivery_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserFavorites(BaseModel):
    user_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadUserFavorites(BaseModel):
    user_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserNotifications(BaseModel):
    user_id: Optional[Union[int, float]]=None
    title: str
    message: Optional[str]=None
    read_status: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadUserNotifications(BaseModel):
    user_id: Optional[Union[int, float]]=None
    title: str
    message: Optional[str]=None
    read_status: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    full_name: Optional[str]=None
    phone: Optional[str]=None
    addresses_json: Optional[str]=None
    avatar_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadUserProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    full_name: Optional[str]=None
    phone: Optional[str]=None
    addresses_json: Optional[str]=None
    avatar_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPromoCoupons(BaseModel):
    code: str = Field(..., max_length=50)
    type: str = Field(..., max_length=20)
    discount_amount: Any = Field(...)
    min_order_amount: Optional[Any]=None
    valid_from_dt: str = Field(..., max_length=100)
    valid_until_dt: str = Field(..., max_length=100)
    is_active: Optional[Union[int, float]]=None
    usage_limit: Optional[Union[int, float]]=None
    used_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserNotifications(BaseModel):
    user_id: Optional[Union[int, float]]=None
    title: str = Field(..., max_length=255)
    message: Optional[str]=None
    read_status: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserNotificationsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    title: str = Field(..., max_length=255)
    message: Optional[str]=None
    read_status: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPromoCouponsId(BaseModel):
    id: str = Field(..., max_length=100)
    code: str = Field(..., max_length=50)
    type: str = Field(..., max_length=20)
    discount_amount: Any = Field(...)
    min_order_amount: Optional[Any]=None
    valid_from_dt: str = Field(..., max_length=100)
    valid_until_dt: str = Field(..., max_length=100)
    is_active: Optional[Union[int, float]]=None
    usage_limit: Optional[Union[int, float]]=None
    used_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMenuCategories(BaseModel):
    name: str = Field(..., max_length=100)
    image_url: Optional[str]=None
    display_order: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMenuCategoriesId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    image_url: Optional[str]=None
    display_order: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    full_name: Optional[str]=None
    phone: Optional[str]=None
    addresses_json: Optional[str]=None
    avatar_url: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    full_name: Optional[str]=None
    phone: Optional[str]=None
    addresses_json: Optional[str]=None
    avatar_url: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPromoBanners(BaseModel):
    image_url: str = Field(..., max_length=255)
    link_url: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    display_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPurchaseOrderItems(BaseModel):
    purchase_order_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    product_name_snapshot: Optional[str]=None
    variant_name: Optional[str]=None
    toppings_json: Optional[str]=None
    quantity: Union[int, float] = Field(...)
    unit_price: Any = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPurchaseOrderItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    purchase_order_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    product_name_snapshot: Optional[str]=None
    variant_name: Optional[str]=None
    toppings_json: Optional[str]=None
    quantity: Union[int, float] = Field(...)
    unit_price: Any = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostProductReviews(BaseModel):
    user_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    rating: Union[int, float] = Field(...)
    comment: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProductReviewsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    rating: Union[int, float] = Field(...)
    comment: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserFavorites(BaseModel):
    user_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserFavoritesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPromoBannersId(BaseModel):
    id: str = Field(..., max_length=100)
    image_url: str = Field(..., max_length=255)
    link_url: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    display_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPurchaseOrders(BaseModel):
    user_id: Optional[Union[int, float]]=None
    status: Optional[str]=None
    subtotal: Any = Field(...)
    discount_amount: Optional[Any]=None
    delivery_fee: Optional[Any]=None
    total_amount: Any = Field(...)
    coupon_code: Optional[str]=None
    delivery_address_json: Optional[str]=None
    payment_method: Optional[str]=None
    payment_status: Optional[str]=None
    razorpay_order_id: Optional[str]=None
    estimated_delivery_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPurchaseOrdersId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    status: Optional[str]=None
    subtotal: Any = Field(...)
    discount_amount: Optional[Any]=None
    delivery_fee: Optional[Any]=None
    total_amount: Any = Field(...)
    coupon_code: Optional[str]=None
    delivery_address_json: Optional[str]=None
    payment_method: Optional[str]=None
    payment_status: Optional[str]=None
    razorpay_order_id: Optional[str]=None
    estimated_delivery_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMenuProducts(BaseModel):
    category_id: Optional[Union[int, float]]=None
    name: str = Field(..., max_length=100)
    description: Optional[str]=None
    base_price: Any = Field(...)
    image_url: Optional[str]=None
    is_available: Optional[Union[int, float]]=None
    is_featured: Optional[Union[int, float]]=None
    discount_percent: Optional[Union[int, float]]=None
    avg_rating: Optional[Any]=None
    variants_json: Optional[str]=None
    toppings_json: Optional[str]=None
    tags_json: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMenuProductsId(BaseModel):
    id: str = Field(..., max_length=100)
    category_id: Optional[Union[int, float]]=None
    name: str = Field(..., max_length=100)
    description: Optional[str]=None
    base_price: Any = Field(...)
    image_url: Optional[str]=None
    is_available: Optional[Union[int, float]]=None
    is_featured: Optional[Union[int, float]]=None
    discount_percent: Optional[Union[int, float]]=None
    avg_rating: Optional[Any]=None
    variants_json: Optional[str]=None
    toppings_json: Optional[str]=None
    tags_json: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetPromoCouponsIdQueryParams(BaseModel):
    """Query parameter validation for get_promo_coupons_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for get_user_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePromoCouponsIdQueryParams(BaseModel):
    """Query parameter validation for delete_promo_coupons_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMenuCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for get_menu_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMenuCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_menu_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPurchaseOrdersIdQueryParams(BaseModel):
    """Query parameter validation for get_purchase_orders_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPromoBannersIdQueryParams(BaseModel):
    """Query parameter validation for get_promo_banners_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPurchaseOrderItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_purchase_order_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePurchaseOrderItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_purchase_order_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProductReviewsIdQueryParams(BaseModel):
    """Query parameter validation for get_product_reviews_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProductReviewsIdQueryParams(BaseModel):
    """Query parameter validation for delete_product_reviews_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserFavoritesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_favorites_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePromoBannersIdQueryParams(BaseModel):
    """Query parameter validation for delete_promo_banners_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePurchaseOrdersIdQueryParams(BaseModel):
    """Query parameter validation for delete_purchase_orders_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserFavoritesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_favorites_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMenuProductsIdQueryParams(BaseModel):
    """Query parameter validation for get_menu_products_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMenuProductsIdQueryParams(BaseModel):
    """Query parameter validation for delete_menu_products_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
