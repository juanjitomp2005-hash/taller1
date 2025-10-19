from django.http import HttpResponse, JsonResponse
from django.views.generic import TemplateView, View
from django import forms
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from .models import Product, CartItem, Cart
from django.conf import settings
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import viewsets
from .serializers import ProductSerializer
from django.db.models import Q
import stripe
import os
import google.generativeai as genai

genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

from rest_framework.decorators import api_view
from rest_framework.response import Response
from .gemini_service import get_ai_response

@api_view(['POST'])
def chat_api(request):
    """
    Endpoint para conversar con la IA de Google Gemini.
    """
    user_message = request.data.get('message', '')

    if not user_message:
        return Response({'error': 'Debe enviar un campo "message"'}, status=400)

    response_message = get_ai_response(user_message)

    return Response({
        'user_message': user_message,
        'assistant_message': response_message
    })


# --- Vista de productos ---
class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer

@api_view(['GET'])
def product_list(request):
    """
    Devuelve lista de productos
    """
    products = Product.objects.all()
    serializer = ProductSerializer(products, many=True)
    return Response(serializer.data)

@api_view(['GET'])
def hello_api(request):
    """
    Devuelve un saludo de prueba.
    """
    return Response({"message": "Hola desde la API de Valakia!"})


# --- Carrito de compras ---
@login_required(login_url='/login/')
def cart_view(request):
    cart, created = Cart.objects.get_or_create(user=request.user)
    items = cart.cartitem_set.all()
    total = sum(item.get_total() for item in items)
    return render(request, 'pages/cart.html', {
        'cart_items': items,
        'total': total
    })

@login_required(login_url='/login/')
def add_to_cart(request, product_id):
    if request.method == "POST":
        product = get_object_or_404(Product, id=product_id)
        cart, created = Cart.objects.get_or_create(user=request.user)
        cart_item, created = CartItem.objects.get_or_create(cart=cart, product=product)
        if not created:
            cart_item.quantity += 1
            cart_item.save()
        
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            total_items = sum(item.quantity for item in cart.cartitem_set.all())
            return JsonResponse({"success": True, "cart_count": total_items})

        return redirect("cart")
    return redirect("index")

@login_required
def remove_from_cart(request, product_id):
    cart = get_object_or_404(Cart, user=request.user)
    product = get_object_or_404(Product, id=product_id)
    cart_item = CartItem.objects.filter(cart=cart, product=product).first()
    if cart_item:
        cart_item.delete()
    return redirect("cart")


# --- Perfil y registro ---
def profile(request):
    return render(request, "pages/profile.html", {"user": request.user})

def register(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("login")
    else:
        form = UserCreationForm()
    return render(request, "pages/register.html", {"form": form})


# --- Página principal ---
class HomePageView(TemplateView):
    template_name = 'pages/home.html'

    def get_context_data(self, **kwargs):
        import random
        context = super().get_context_data(**kwargs)
        productos_mas_vendidos = Product.objects.order_by('-cantidad_vendidos')[:4]
        context['productos_mas_vendidos'] = productos_mas_vendidos
        producto_dia = Product.objects.filter(es_producto_dia=True).first()
        if producto_dia:
            context['producto_aleatorio'] = producto_dia
        else:
            productos = list(Product.objects.all())
            context['producto_aleatorio'] = random.choice(productos) if productos else None
        # Contar productos en carrito si autenticado
        if self.request.user.is_authenticated:
            cart, _ = Cart.objects.get_or_create(user=self.request.user)
            context['cart_count'] = sum(item.quantity for item in cart.cartitem_set.all())
        else:
            context['cart_count'] = 0
        return context


# --- Página "About" ---
class AboutPageView(TemplateView):
    template_name = 'pages/about.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update({
            "title": "About us - Online Store",
            "subtitle": "About us",
            "description": "This is an about page ...",
            "author": "Developed by: Juan Jose Montoya",
        })
        return context


# --- Listado y detalle de productos ---
class ProductIndexView(View):
    template_name = 'pages/products/index.html'
 
    def get(self, request):
        query = request.GET.get("q")
        order = request.GET.get("order")
        products = Product.objects.all()
        if query:
            products = products.filter(Q(name__icontains=query))
        if order == "price_asc":
            products = products.order_by("price")
        elif order == "price_desc":
            products = products.order_by("-price")

        # Contar productos en carrito si autenticado
        if request.user.is_authenticated:
            cart, _ = Cart.objects.get_or_create(user=request.user)
            cart_count = sum(item.quantity for item in cart.cartitem_set.all())
        else:
            cart_count = 0

        viewData = {
            "title": "Products - Online Store",
            "subtitle": "List of products",
            "products": products,
            "query": query,
            "cart_count": cart_count,
        }
        return render(request, self.template_name, viewData)


class ProductShowView(View):
    template_name = 'pages/products/show.html'
 
    def get(self, request, id):
        viewData = {}
        product = Product.objects.get(pk=id)
        viewData["title"] = product.name + " - Online Store"
        viewData["subtitle"] = product.name + " - Product information"
        viewData["product"] = product
        if request.user.is_authenticated:
            cart, _ = Cart.objects.get_or_create(user=request.user)
            cart_count = sum(item.quantity for item in cart.cartitem_set.all())
        else:
            cart_count = 0
        viewData["cart_count"] = cart_count
        return render(request, self.template_name, viewData)


# --- Creación de productos ---
class ProductForm(forms.Form):
    name = forms.CharField(required=True)
    price = forms.FloatField(required=True)

class ProductCreateView(View):
    template_name = 'pages/products/create.html'

    def get(self, request):
        form = ProductForm()
        viewData = {"title": "Create product", "form": form}
        return render(request, self.template_name, viewData)

    def post(self, request):
        form = ProductForm(request.POST)
        if form.is_valid():
            return redirect("products") 
        else:
            viewData = {"title": "Create product", "form": form}
            return render(request, self.template_name, viewData)
