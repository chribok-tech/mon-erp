import json
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Product, Sale, SaleItem, Customer
from django.utils import timezone
from django.db.models import Sum, F
from datetime import date

def caisse(request):
    products = Product.objects.all()
    customers = Customer.objects.all()
    return render(request, 'core/caisse.html', {'products': products, 'customers': customers})

@csrf_exempt
def valider_vente(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        items = data.get('items', [])
        customer_id = data.get('customer_id')
        paid = float(data.get('paid') or 0)
        total = 0
        customer = None
        if customer_id:
            customer = Customer.objects.get(id=customer_id)
        sale = Sale.objects.create(customer=customer, total=0, paid=paid)
        for item in items:
            product = Product.objects.get(id=item['id'])
            product.stock -= item['qty']
            product.save()
            SaleItem.objects.create(sale=sale, product=product, quantity=item['qty'], price=product.sell_price)
            total += float(product.sell_price) * item['qty']
        sale.total = total
        sale.save()
        # Si crédit : la dette augmente
        reste = total - paid
        if customer and reste > 0:
            customer.debt += reste
            customer.save()
        return JsonResponse({'status': 'ok', 'total': total, 'reste': reste, 'sale_id': sale.id})
    return JsonResponse({'status': 'error'})
def dashboard(request):
    today = date.today()
    # Ventes d'aujourd'hui
    sales_today = Sale.objects.filter(date__date=today)
    total_today = sales_today.aggregate(Sum('total'))['total__sum'] or 0
    nb_ventes = sales_today.count()

    # Bénéfice du jour : (prix vente - prix achat) * quantité
    items_today = SaleItem.objects.filter(sale__date__date=today)
    benefice = 0
    for item in items_today:
        benefice += (float(item.price) - float(item.product.buy_price)) * item.quantity

    # Produits en alerte
    low_stock = Product.objects.filter(stock__lte=F('alert_stock'))

    # Total dettes clients
    total_dettes = Customer.objects.aggregate(Sum('debt'))['debt__sum'] or 0
    clients_endettes = Customer.objects.filter(debt__gt=0)
    context = {
        'total_today': total_today,
        'nb_ventes': nb_ventes,
        'benefice': benefice,
        'low_stock': low_stock,
        'total_dettes': total_dettes,
        'clients_endettes': clients_endettes,
    }
    return render(request, 'core/dashboard.html', context)
@csrf_exempt
def payer_dette(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        customer_id = data.get('customer_id')
        montant = float(data.get('montant') or 0)
        customer = Customer.objects.get(id=customer_id)
        customer.debt -= montant
        if customer.debt < 0:
            customer.debt = 0
        customer.save()
        return JsonResponse({'status': 'ok', 'nouvelle_dette': customer.debt})
    return JsonResponse({'status': 'error'})
def recu(request, sale_id):
    sale = Sale.objects.get(id=sale_id)
    items = SaleItem.objects.filter(sale=sale)
    return render(request, 'core/recu.html', {'sale': sale, 'items': items})