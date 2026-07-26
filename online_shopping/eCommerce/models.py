from django.db import models
from django.contrib.auth.models import User


class Store(models.Model):
    """
    Model representing a eCommerce store.

    Fields:
    - name: CharField for the store name with a maximum length of 100 characters.
    - location: CharField for the store's physical location with a maximum 255
    characters.
    - description: TextField for the store description.

    Methods:
    - __str__: Returns a string representation of the store, showing the name.

    :param models.Model: Django's base model class.

    Meta class:
    - contains a list of permissions for users of different roles in relation to the store/s.
    """
    name = models.CharField(max_length=100)
    # The name of the store, like "Tech Store" or "Fashion Hub"

    location = models.CharField(max_length=255)
    # The physical address or location of the store

    description = models.TextField(blank=True)
    # A longer description of the store; it’s optional (can be empty)

    def __str__(self):
        # This makes it easier to see the store’s name when printing or in
        # admin pages
        return self.name

    class Meta:
        # These are special permissions for users who can add, change, delete,
        # or view stores
        permissions = [
            ("add_stores", "Can add stores"),
            ("change_stores", "Can change stores"),
            ("delete_stores", "Can delete stores"),
            ("view_stores", "Can view stores"),
        ]


class Product(models.Model):
    """
    Model representing an eCommerce store product.

    Fields:
    - name: CharField for the product name with a maximum length of 100 characters.
    - content: TextField for the product description.
    - price: DecimalField for the product price with a maximum 10 digits, set to 2
    decimal places.
    - stock: PositiveIntegerField for the available product stock.

    Relationships:
    - store: ForeignKey representing the store the product belongs.

    Methods:
    - __str__: Returns a string representation of the product, showing the name
    of the product.

    :param models.Model: Django's base model class.

    Meta class:
    - contains a list of permissions for users of different roles in relation to the
    product/s.
    """

    store = models.ForeignKey(Store, on_delete=models.CASCADE)

    name = models.CharField(max_length=100, default="")
    # The name of the product, like "T-shirt" or "Laptop"

    description = models.TextField(blank=True)
    # A longer description of the product; it’s optional (can be empty)

    price = models.DecimalField(max_digits=10, decimal_places=2)
    # The price of the product, with up to 10 digits total and 2 decimal
    # places for cents

    stock = models.PositiveIntegerField()
    # How many items are available in stock (only positive numbers allowed)

    def __str__(self):
        # This makes it easier to see the product’s name when printing or in
        # admin pages
        return self.name

    class Meta:
        # These are special permissions for users who can add, change, delete,
        # or view products
        permissions = [
            ("add_products", "Can add products"),
            ("change_products", "Can change products"),
            ("delete_products", "Can delete products"),
            ("view_products", "Can view products"),
            ("add_to_cart", "Can add products to cart"),
            ("checkout", "Can checkout products"),
        ]


class Review(models.Model):
    """
    Model representing a product's review.

    Fields:
    - reviewer_name: CharField for the name of the product reviewer with a maximum length
    of 100 characters.
    - rating: PositiveIntegerField for the product rating.
    - comment: TextField for the reviewer's comment on the product.
    - verified: BooleanField defaulted to false for whether the review is verified or not.
    - status: CharField for the status of the review (verified/unverified) sith a maximum
    length of 100 characters.

    Relationships:
    - product: ForeignKey representing the product reviewed.

    Methods:
    - __str__: Returns a string representation of the review, showing the product and its
    rating.

    :param models.Model: Django's base model class.

    Meta class:
    - contains a list of permissions for users of different roles in relation to the
    review/s.
    """

    product = models.ForeignKey(Product, on_delete=models.CASCADE)

    reviewer_name = models.CharField(max_length=100, default="")
    # The name of the person who wrote the review

    rating = models.PositiveIntegerField()
    # The rating given to the product, typically on a scale (e.g., 1 to 5)

    comment = models.TextField(blank=True)
    # An optional comment about the product; can be empty

    verified = models.BooleanField(default=False)

    status = models.CharField(max_length=100, default="")

    def __str__(self):
        # This makes it easier to see the review’s rating when printing or in
        # admin pages
        return f"Review for {self.product}: {self.rating} stars"

    class Meta:
        # These are special permissions for users who can add or view reviews
        permissions = [
            ("add_reviews", "Can add reviews"),
            ("view_reviews", "Can view reviews"),
        ]


class Order(models.Model):
    """
    Model representing purchase orders of products.

    Fields:
    - order_date: DateTimeField set to the current date and time when the order
    was checked out.

    Relationships:
    - author: ForeignKey representing the product ordered.
    - buyer: ForeignKey representing the User who made checked out an order.

    Methods:
    - __str__: Returns a string representation of the order, showing the buyer id
    and the product id.

    :param models.Model: Django's base model class.
    """

    product_id = models.ForeignKey(Product, on_delete=models.CASCADE)

    buyer = models.ForeignKey(User, on_delete=models.CASCADE)

    order_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):

        return f" Buyer id: {self.buyer} and product id: {self.product_id}"
