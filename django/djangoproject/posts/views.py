from django.shortcuts import render
#from .forms import ItemForm, InstitutionForm, CollectionForm, ConditionReportForm
from .models import (
    Account,
    Candidate,
    Post,
)

def home_page(request):
    accounts = Account.objects.all()
    return render(request, "posts/home.html", {
        "accounts": accounts.order_by("handle"),
    })