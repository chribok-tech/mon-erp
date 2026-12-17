from django.db import models

class Customer(models.Model):
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20, blank=True)
    debt = models.FloatField(default=0)
    def __str__(self):
        return self.name

class Product(models.Model):
    name = models.CharField(max_length=100)
    buy_price = models.FloatField()
    sell_price = models.FloatField()
    stock = models.IntegerField(default=0)
    alert_stock = models.IntegerField(default=5)
    def __str__(self):
        return self.name

class Sale(models.Model):
    customer = models.ForeignKey(Customer, null=True, blank=True, on_delete=models.SET_NULL)
    total = models.FloatField(default=0)
    paid = models.FloatField(default=0)
    date = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return f"Vente {self.id} - {self.total} CDF"

class SaleItem(models.Model):
    sale = models.ForeignKey(Sale, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.IntegerField()
    price = models.FloatField()