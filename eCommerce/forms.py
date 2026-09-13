from django import forms
from .models import Store, Product


class StoreForm(forms.ModelForm):
    """
    Form for updating Store objects.

    Fields:
    -name = CharField for store name

    -location = CharField for store physical location

    description = TextField for store description

    Meta class:
    - Defines the model to use (Store) and the fields to include in the
    form.

    :param forms.ModelForm: Django's ModelForm class.
    """

    class Meta:
        model = Store
        fields = ["name", "location", "description"]


class ProductForm(forms.ModelForm):
    """
    Form for updating Product objects.

    Fields:
    -name = CharField for product name

    -description = TextField for product description

    price = DecimalField for product price

    stock = PositiveIntegerField for product available stock

    Meta class:
    - Defines the model to use (Product) and the fields to include in the
    form.

    :param forms.ModelForm: Django's ModelForm class.
    """

    class Meta:
        model = Product
        fields = ["name", "description", "price", "stock"]
