from django.urls import path, include
from django.contrib.auth import views as auth_views
from rest_framework.routers import DefaultRouter
from . import views
from .views import (
    HomePageView, AboutPageView, ProductIndexView, ProductShowView,
    ProductCreateView, register, cart_view, add_to_cart, remove_from_cart,
    hello_api, product_list, ProductViewSet
)

# --- API Router (Django REST Framework) ---
router = DefaultRouter()
router.register(r'products', ProductViewSet)  # DRF viewset

# --- URL Patterns ---
urlpatterns = [
    # Páginas principales (templates)
    path('', HomePageView.as_view(), name='home'),
    path('about/', AboutPageView.as_view(), name='about'),
    path('products/', ProductIndexView.as_view(), name='products'),       # template lista
    path('products/<str:id>/', ProductShowView.as_view(), name='show'),   # template detalle
    path('products/create/', ProductCreateView.as_view(), name='form'),

    # Autenticación
    path('login/', auth_views.LoginView.as_view(template_name='pages/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='/login/'), name='logout'),
    path('register/', register, name='register'),

    # Carrito
    path('cart/', cart_view, name='cart'),
    path('cart/add/<int:product_id>/', add_to_cart, name='add_to_cart'),
    path('cart/remove/<int:product_id>/', remove_from_cart, name='remove_from_cart'),

    # API endpoints
    path('api/hello/', hello_api, name='hello_api'),
    path('api/products-list/', product_list, name='product_list'),  # JSON lista de productos
    path('api/', include(router.urls)),                             # DRF ProductViewSet
    path('chat/', views.chat_api, name='chat_api'),
]
