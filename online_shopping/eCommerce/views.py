from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponseRedirect
from django.urls import reverse
from django.core.exceptions import ObjectDoesNotExist
from .models import Product, Store, Review, Order
from .utils import build_checkout_email  # Import the email building
# utility function
from .forms import StoreForm, ProductForm


def is_vendor_view(request):
    """
    View to test if the current user is a vendor.

    :param request: HTTP request object.
    :return: True if user is a vendor or False if user is not a vendor.
    """
    is_vendor = request.user.groups.filter(name='Vendors').exists()

    return is_vendor


def is_buyer_view(request):
    """
    View to test if the current user is a buyer.

    :param request: HTTP request object.
    :return: True if user is a buyer or False if user is not a buyer.
    """
    is_buyer = request.user.groups.filter(name='Buyers').exists()

    return is_buyer


def view_store_page(request, pk):
    """
    View to view at store.

    :param request: HTTP request object.
    :param pk: Primary key of the post to be updated.
    :return: Rendered template for  the specified store.
    """
    user = request.user  # Get the current logged-in user

    is_vendor = is_vendor_view(request)
    products = list_store_products(pk)

    # Check if user has permission to view stores
    if user.has_perm('eCommerce.view_store') or user.has_perm('eCommerce.view_stores'):
        store = get_object_or_404(Store, pk=pk)
        context = {"is_vendor": is_vendor, "store": store, "products":products}
        return render(request, "eCommerce/store_page.html", context=context)

    # If user does not have permission to view stores, show error
    return render(request, 'eCommerce/store_page.html', {
        'error': 'You do not have permission to view this store.'
    })


def update_store(request, pk):
    """
    View to update an existing store.

    :param request: HTTP request object.
    :param pk: Primary key of the store to be updated.
    :return: Rendered template for updating the specified store.
    """

    user = request.user  # Get the currently logged-in user
    # Check if user has permission to change stores

    # Find the store in the database
    store = get_object_or_404(Store, pk=pk)

    if user.has_perm('eCommerce.change_store') or user.has_perm('eCommerce.change_stores'):
        if request.method == 'POST':

            form = StoreForm(request.POST, instance=store)
            if form.is_valid():
                store = form.save(commit=False)
                store.save()
                return HttpResponseRedirect(reverse('eCommerce:stores_list'))
        else:
            form = StoreForm(instance=store)
        return render(request, "eCommerce/change_store.html", {"form": form})

    # If user does not have permission, show error
    return render(request, 'eCommerce/store_page.html', {
        'error': 'You do not have permission to change stores.'
    })


def update_product(request, pk):
    """
    View to update an existing store.

    :param request: HTTP request object.
    :param pk: Primary key of the store to be updated.
    :return: Rendered template for updating the specified store.
    """

    user = request.user  # Get the currently logged-in user

    # Find the product in the database
    product = get_object_or_404(Product, pk=pk)

    # Check if user has permission to change products
    if user.has_perm('eCommerce.change_product') or user.has_perm('eCommerce.change_products'):
        if request.method == 'POST':

            form = ProductForm(request.POST, instance=product)
            if form.is_valid():
                product = form.save(commit=False)
                product.save()
                return HttpResponseRedirect(reverse('eCommerce:products_list'))
        else:
            form = ProductForm(instance=product)
        return render(request, "eCommerce/change_price.html", {"form": form})

    # If user does not have permission, show error
    return render(request, 'eCommerce/change_price.html', {
        'error': 'You do not have permission to change prices.'
    })


def add_product(request, pk):
    """
    View to add new product.

    :param request: HTTP request object.
    :param pk: Primary key of the store the product is being added to.
    :return: Redirect to products' list template if all fields have been filled in
    the add product form in valid formats, else render the add product form template
    and error message.
    """
    user = request.user  # Get the currently logged-in user

    # Check if user has permission to add products
    if user.has_perm('eCommerce.add_product') or user.has_perm('eCommerce.add_products'):
        if request.method == 'POST':
            store_id = get_object_or_404(Store, pk=pk)
            product_name = request.POST.get('product')  # Get product from database
            description = request.POST.get('description')  # Get description from form
            price = request.POST.get('price')  # Get price from form
            stock = request.POST.get('stock')  # Get stock from form

            # Check all fields were filled out
            if not product_name or not price or not stock:
                return render(request, 'eCommerce/add_product.html', {
                    'error': 'Please provide store name, product name, price, and stock.'
                })

            try:
                # Create a new product in the database
                product = Product(
                    store=store_id,
                    name=product_name,
                    description=description,
                    price=float(price),
                    stock=int(stock)
                )
                product.save()  # Save the new product to the database

                # After success, redirect user to products list
                return HttpResponseRedirect(reverse('eCommerce:products_list'))
            except ValueError:
                # If price or stock isn't a valid number, show error
                return render(request, 'eCommerce/add_product.html', {
                    'error': 'Invalid price or stock format.'
                })

        # Show form when page is first loaded (GET request)
        return render(request, 'eCommerce/add_product.html')

    # If user does not have permission, show error
    return render(request, 'eCommerce/add_product.html', {
        'error': 'You do not have permission to add products.'
    })


def add_store(request):
    """
    View to add new store.

    :param request: HTTP request object..
    :return: Redirect to sstores' list template if all fields have been filled in
    the add store form in valid formats, else render the add store form template
    and error message.
    """
    user = request.user  # Get the currently logged-in user

    # Check if user has permission to add stores
    if user.has_perm('eCommerce.add_store') or user.has_perm('eCommerce.add_stores'):
        if request.method == 'POST':
            store_name = request.POST.get('name')  # Get store name from form
            location = request.POST.get('location')  # Get location from form
            description = request.POST.get('description')  # Get description from form

            # Check both fields were filled out
            if not store_name or not location:
                return render(request, 'eCommerce/add_store.html', {
                    'error': 'Please provide both store name and location.'
                })

            try:
                # Create a new store in the database
                store = Store(name=store_name, location=location, description=description)
                store.save()  # Save the new store to the database

                # After success, redirect user to store list page
                return HttpResponseRedirect(reverse('eCommerce:stores_list'))
            except Exception as e:
                # If any error occurs during saving, show error
                return render(request, 'eCommerce/add_store.html', {
                    'error': f'Error adding store: {str(e)}'
                })

        # Show form when page is first loaded (GET request)
        return render(request, 'eCommerce/add_store.html')

    # If user does not have permission, show error
    return render(request, 'eCommerce/add_store.html', {
        'error': 'You do not have permission to add stores.'
    })


def add_product_review(request, pk):
    """
    View to add product review.

    :param request: HTTP request object.
    :param pk: Primary key of the product being reviewed.
    :return: Redirect to products' list template if all fields have been filled in
    the add review form in valid formats, else render the add review form template
    and error message.
    """
    user = request.user  # Get the currently logged-in user
    is_verified = Order.objects.filter(
        buyer=request.user.id,
        product_id=pk
        ).count() > 0

    verified = "Verified"

    unverified = "Unverified"

    is_buyer = is_buyer_view(request)
    context = {"is_buyer": is_buyer}

    # Check if user has permission to add reviews
    if user.has_perm('eCommerce.add_review') or user.has_perm('eCommerce.add_reviews'):

        if request.method == 'POST':
            product_id = get_object_or_404(Product, pk=pk)  # Get product id from database
            reviewer_name = request.user.username
            rating = request.POST.get('rating')  # Get rating from form
            comment = request.POST.get('comment')  # Get review comment from form

            # Check all fields were filled out
            if not rating or not comment:
                return render(request, 'eCommerce/add_review.html', {
                    'error': 'Please provide reviewer name, rating, and comment.'
                })

            try:

                if is_verified:
                    # Create a new review for the product
                    review = Review(
                        product=product_id, reviewer_name=reviewer_name,
                        rating=int(rating), comment=comment,
                        verified=True, status=verified)
                    review.save()  # Save the new review to the database

                else:
                    # Create a new review for the product
                    review = Review(
                        product=product_id, reviewer_name=reviewer_name,
                        rating=int(rating), comment=comment,
                        verified=False, status=unverified)
                    review.save()  # Save the new review to the database

                # After success, redirect user to product page
                return HttpResponseRedirect(reverse('eCommerce:products_list'))
            except ValueError:
                # If rating isn't a valid number, show error
                return render(request, 'eCommerce/add_review.html', {
                    'error': 'Invalid rating format.'
                })
            except ObjectDoesNotExist:
                # If product name does not exist in database, show error
                return render(request, 'eCommerce/add_review.html', {
                    'error': 'Product not found.'
                })

        # Show form when page is first loaded (GET request)
        return render(request, 'eCommerce/add_review.html', context=context)

    # If user does not have permission, show error
    return render(request, 'eCommerce/add_review.html', {
        'error': 'You do not have permission to add reviews.'
    })


def delete_store(request, pk):
    """
    View to delete store.

    :param request: HTTP request object.
    :param pk: Primary key of the store to be deleted.
    :return: Render the cornfirm delete page to confirm the store deletion.
    """

    user = request.user  # Get the currently logged-in user

    # Check if user has permission to delete stores
    if user.has_perm('eCommerce.delete_store') or user.has_perm('eCommerce.delete_stores'):
        store = get_object_or_404(Store, pk=pk)
        return render(request, "eCommerce/confirm_delete_store.html", {"store": store})

    # If user does not have permission, show error
    return render(request, 'eCommerce/store_page.html', {
        'error': 'You do not have permission to delete stores.'
    })


def confirm_delete_store(request, pk):
    """
    View to confirm deletion of a store.

    :param request: HTTP request object.
    :param pk: Primary key of the store to be deleted.
    :return: Redirect to stores' list page if the deletion was successful.
    """
    user = request.user  # Get the currently logged-in user

    # Check if user has permission to delete stores
    if user.has_perm('eCommerce.delete_store') or user.has_perm('eCommerce.delete_stores'):
        try:
            # Find the store from the database by its primary key
            store = get_object_or_404(Store, pk=pk)

            if request.method == 'POST':

                store.delete()  # Delete the store from the database
                return HttpResponseRedirect(reverse('eCommerce:stores_list'))
                # Redirect to store list page after deletion

            # If page is opened normally (GET request), show confirmation form
            return render(request, 'eCommerce/confirm_delete_store.html', {'store': store})

        except ObjectDoesNotExist:
            # If store name does not exist in database, show error
            return render(request, 'eCommerce/store_page.html', {
                'error': 'Store not found.'
            })

    # If user does not have permission, show error
    return render(request, 'eCommerce/store_page.html', {
        'error': 'You do not have permission to delete stores.'
    })


def delete_product(request, pk):
    """
    View to delete product.

    :param request: HTTP request object.
    :param pk: Primary key of the product to be deleted.
    :return: Render the cornfirm delete page to confirm the product deletion.
    """
    user = request.user  # Get the currently logged-in user

    # Check if user has permission to delete products
    if user.has_perm('eCommerce.delete_product') or user.has_perm('eCommerce.delete_products'):
        product = get_object_or_404(Product, pk=pk)
        return render(request, "eCommerce/confirm_delet_product.html", {"product": product})

    # If user does not have permission, show error
    return render(request, 'eCommerce/products_list.html', {
        'error': 'You do not have permission to delete products.'
    })


def confirm_delete_product(request, pk):
    """
    View to confirm deletion of a product.

    :param request: HTTP request object.
    :param pk: Primary key of the product to be deleted.
    :return: Redirect to products' list page if the deletion was successful.
    """
    user = request.user  # Get the currently logged-in user

    # Check if user has permission to delete products
    if user.has_perm('eCommerce.delete_product') or user.has_perm('eCommerce.delete_products'):
        try:
            product = get_object_or_404(Product, pk=pk)

            if request.method == 'POST':

                product.delete()  # Delete the product from the database
                return HttpResponseRedirect(reverse('eCommerce:products_list'))
                # Redirect to store page after deletion

            # If page is opened normally (GET request), show confirmation form
            return render(request, 'eCommerce/confirm_delete_product.html', {'product': product})

        except ObjectDoesNotExist:
            # If product name does not exist in database, show error
            return render(request, 'eCommerce/products_list.html', {
                'error': 'Product not found.'
            })

    # If user does not have permission, show error
    return render(request, 'eCommerce/products_list.html', {
        'error': 'You do not have permission to delete products.'
    })


def add_item_to_cart(request):
    """
    View to add products to a cart.

    :param request: HTTP request object.
    :return: Redirect to the main cart page template.
    """
    # Get item name and quantity from POST form submission
    item = request.POST.get('item')
    quantity = request.POST.get('quantity')

    # If either is missing, redirect to cart page without changing anything
    if not item or not quantity:
        return redirect('eCommerce:main_cart_page')

    try:
        # Convert quantity to integer, and set to 1 if invalid or less than 1
        quantity = int(quantity)
        if quantity < 1:
            quantity = 1
    except ValueError:
        quantity = 1

    # Get existing cart from session, or empty dictionary if none
    cart = request.session.get('cart', {})

    # If item already in cart, add to existing quantity, otherwise add new item
    if item in cart:
        cart[item] += quantity
    else:
        cart[item] = quantity

    # Save updated cart back into session so it persists
    request.session['cart'] = cart
    request.session.modified = True  # Mark session as changed

    # Redirect user to cart page after adding item
    return redirect(reverse('eCommerce:main_cart_page'))


def retrieve_products(request):
    """
    View to retrieve products from a session cart if a cart exists in the
    session.

    :param request: HTTP request object.
    :return: products' list
    """
    products = []
    session = request.session

    # If cart exists in session, load products and their quantities
    if 'cart' in session:
        for name, quantity in session['cart'].items():
            try:
                # Get product from database by name
                product = Product.objects.get(name=name)
                # Add product and quantity as a dictionary to list
                products.append({'product': product, 'quantity': quantity})
            except Product.DoesNotExist:
                # Skip if product not found (may have been deleted)
                pass

    return products


def show_user_cart(request):
    """
    View to display the user cart.

    :param request: HTTP request object..
    :return: Render the main cart page template.
    """
    # Get list of products and quantities from the session cart
    cart_items = retrieve_products(request)

    total_price = 0  # Start total price at zero

    # Calculate subtotal for each cart item and total price for whole cart
    for item in cart_items:
        subtotal = item['product'].price * item['quantity']
        item['subtotal'] = subtotal  # Add subtotal to item dictionary
        total_price += subtotal

    # Render cart page, passing in items and total price
    return render(request, 'eCommerce/main_cart_page.html', {
        'cart': cart_items,
        'total_price': total_price,
    })


def list_stores(request):
    """
    View to list all the stores in the database.

    :param request: HTTP request object.
    :return: Render the stores list template.
    """
    # Get all stores from the database
    stores = Store.objects.all()
    is_vendor = is_vendor_view(request)
    context = {"is_vendor": is_vendor, "stores": stores}

    # Show stores list page, passing stores to template
    return render(request, 'eCommerce/stores_list.html', context=context)


def list_products(request):
    """
    View to list all the products in the database.

    :param request: HTTP request object.
    :return: Render the products' list template.
    """
    # Get all products from database
    products = Product.objects.all()
    is_vendor = is_vendor_view(request)
    context = {"is_vendor": is_vendor, "products": products}

    # Show products list page, passing products to template
    return render(request, 'eCommerce/products_list.html', context=context)


def list_store_products(pk):
    """
    View to list all the products of a particular store.

    :param pk: Primary key of the store the products belong to.
    :return: the products of the specified store.
    """
    # Get all products from database
    product = Product.objects.filter(store=pk)

    # Show products list page, passing products to template
    return product


def list_reviews(request):
    """
    View to  list all the product reviews in the database.

    :param request: HTTP request object..
    :return: Redirect to reviews' list page.
    """
    # Get all reviews from database
    reviews = Review.objects.all()
    is_vendor = is_vendor_view(request)
    context = {"is_vendor": is_vendor, "reviews": reviews}

    # Show reviews list page, passing reviews to template
    return render(request, 'eCommerce/reviews_list.html', context=context)


def clear_cart(request):
    """
    View to clear the session cart if it exists.

    :param request: HTTP request object.
    :return: Redirect to the main cart page template.
    """
    # Empty the cart by setting session cart to empty dictionary
    request.session['cart'] = {}
    request.session.modified = True  # Mark session as changed

    # Redirect to cart page after clearing
    return redirect('eCommerce:main_cart_page')


def checkout_cart(request):
    """
    View to checkout a user's cart.

    :param request: HTTP request object.
    :return: Render the checkout cart confirmation template.
    """
    user = request.user  # Get the currently logged-in user

    # Check if user has permission to checkout
    if user.has_perm('eCommerce.checkout'):
        # Retrieve products and quantities from the session cart
        cart_items = retrieve_products(request)

        total_price = 0  # Start total price at zero


        # Calculate subtotal for each cart item and total price for whole cart
        for item in cart_items:
            subtotal = item['product'].price * item['quantity']
            item['subtotal'] = subtotal  # Add subtotal to item dictionary
            total_price += subtotal

        # Create an order for  each product in the cart
        for item in cart_items:
            product = item['product']
            order = Order(product_id=product, buyer=user)
            order.save()  # save each product order into the database

        for item in cart_items:
            # Find the product in the database
            product = get_object_or_404(Product, pk=item['product'].id)

            item['product'].stock -= item['quantity']
            product.stock = item['product'].stock
            product.save()

        # Send checkout email to the user with order details
        send_checkout_email(request, cart_items, total_price)

        # Clear the cart after checkout
        request.session['cart'] = {}
        request.session.modified = True  # Mark session as changed

        # Return a confirmation page after checkout
        return render(request, 'eCommerce/checkout_confirmation.html')

    # If user does not have permission, show error
    return render(request, 'eCommerce/main_cart_page.html', {
        'error': 'You do not have permission to checkout.'
    })


def send_checkout_email(request, order_items, total_cost):
    """
    View to send the checkout email confirming the purchase made by the user.

    :param request: HTTP request object.
    :param order_items: the items purchased by the user.
    :param total_cost: the total cost of the user's purchase.
    :return: Redirect to the checkout confirmation page.
    """
    user = request.user  # Get the currently logged-in user

    # Call the utility function to build the email
    email = build_checkout_email(user, order_items, total_cost)

    # Send the email to the user
    email.send()

    # Redirect to a confirmation page after sending the email
    return redirect('eCommerce:checkout_cart')


def view_review_details(request):
    """
    View to view the details of a product review.

    :param request: HTTP request object.
    :return: Render the review page.
    """
    try:
        # Get the review by its ID
        review = Review.objects.get(id=id)

        # Render the review detail page with the review information
        return render(request, 'eCommerce/review_page.html', {'review': review})
    except Review.DoesNotExist:
        # If the review does not exist, show an error message
        return render(request, 'eCommerce/review_page.html', {
            'error': 'Review not found.'
        })
