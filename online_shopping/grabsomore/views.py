from django.shortcuts import render, redirect
from django.contrib.auth.models import User, Group, Permission  # Django's built-in user, group, and permission models
from django.contrib.auth import authenticate, login, logout  # Functions to handle login and logout
from django.http import HttpResponseRedirect, HttpResponse  # For redirecting users or sending responses
from django.urls import reverse, reverse_lazy  # Helps get URLs by their names
from django.contrib.auth.decorators import login_required  # Makes sure only logged-in users can access pages
from datetime import datetime
import secrets  # For generating secure random tokens
from datetime import timedelta
from hashlib import sha1  # To hash tokens securely
from django.utils import timezone  # Better way to handle dates and times in Django
from django.core.exceptions import ObjectDoesNotExist  # For handling cases when an object is not found
from .utils import generate_reset_url, build_email  # Helper functions for email and token generation
from .models import ResetToken # Our custom model to store reset tokens and user profiles
from django.core.mail import EmailMessage  # To send emails
from django.contrib.auth.hashers import make_password  # To hash passwords before saving

# This function handles user login
def login_user(request):
    """
    View to log a user into the eCommerce app.

    :param request: HTTP request object.
    :return: Redirect to the welcome page if the correct login details
    are presented, else render the login page with error message.
    """
    # When the login form is submitted
    if request.method == 'POST':
        # Get username and password from the form
        username = request.POST.get('username')
        password = request.POST.get('password')
        user_type = request.POST.get('user_type')

        # Check if the username and password match a user in the database
        user = authenticate(request, username=username, password=password,
                            user_type=user_type)

        if user is not None:
            login(request, user)  # Log the user in and start their session

            # Set the session to expire if the user leaves the browser
            request.session.set_expiry(0)

            # Save some user info in the session (optional, but useful)
            request.session['user_id'] = user.id
            request.session['username'] = user.username

            # Redirect user to the welcome page after successful login
            return HttpResponseRedirect(reverse('grabsomore:welcome'))
        else:
            # If login failed, reload login page with an error message
            return render(request, 'grabsomore/login.html',
            {'error': 'Invalid credentials'})

    # If the user just opened the login page, show the login form
    return render(request, 'grabsomore/login.html')


# This function handles user registration (signing up)
def register_user(request):
    """
    View to register a new user to the app and assign specific
    permissions according to the chosen role.

    :param request: HTTP request object.
    :return: Redirect to welcome page if registration details are validated, else
    render the registration page with a specific error message.
    """
    if request.method == 'POST':
        # Get data from the form
        username = request.POST.get('username')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        email = request.POST.get('email')
        user_type = request.POST.get('user_type')  # Either 'Vendors' or 'Buyers'

        email_exists = User.objects.filter(email=email).exists()

        if not email_exists:
            if password == confirm_password:
                user = User.objects.create_user(username=username,
                                                password=password, email=email)

            else:
                # If password and confirmation password do not match,
                # reload login page with an error message
                return render(request, 'grabsomore/register.html',
                              {'error': 'Password and confirmation password do not match'})
        else:
            return render(request, 'grabsomore/register.html',
                          {'error': 'Email already registered'})

        # Set the user type
        user.user_type = user_type
        user.save()

        if user_type == 'Vendors':
            # Try to add the new user to the 'Vendors' group (if it exists)
            try:
                vendors_group, created = Group.objects.get_or_create(name='Vendors')
                user.groups.add(vendors_group)
            except Group.DoesNotExist:
                pass  # If group doesn't exist, just ignore

            # Try to give the user permission to add stores (fallback)
            try:
                permission = Permission.objects.get(
                                                    codename='add_stores',
                                                    content_type__app_label='eCommerce'
                                                    )
                user.user_permissions.add(permission)
            except Permission.DoesNotExist:
                pass  # Ignore if permission doesn't exist

            # Try to give the user permission to change stores (fallback)
            try:
                permission = Permission.objects.get(
                                                    codename='change_stores',
                                                    content_type__app_label='eCommerce'
                                                    )
                user.user_permissions.add(permission)
            except Permission.DoesNotExist:
                pass  # Ignore if permission doesn't exist

            # Try to give the user permission to delete stores (fallback)
            try:
                permission = Permission.objects.get(
                                                    codename='delete_stores',
                                                    content_type__app_label='eCommerce'
                                                    )
                user.user_permissions.add(permission)
            except Permission.DoesNotExist:
                pass  # Ignore if permission doesn't exist

            # Try to give the user permission to view stores (fallback)
            try:
                permission = Permission.objects.get(
                                                    codename='view_stores',
                                                    content_type__app_label='eCommerce'
                                                    )
                user.user_permissions.add(permission)
            except Permission.DoesNotExist:
                pass  # Ignore if permission doesn't exist

            # Try to give the user permission to add products (fallback)
            try:
                permission = Permission.objects.get(
                                                    codename='add_products',
                                                    content_type__app_label='eCommerce'
                                                    )
                user.user_permissions.add(permission)
            except Permission.DoesNotExist:
                pass  # Ignore if permission doesn't exist

            # Try to give the user permission to change products (fallback)
            try:
                permission = Permission.objects.get(
                                                    codename='change_products',
                                                    content_type__app_label='eCommerce'
                                                    )
                user.user_permissions.add(permission)
            except Permission.DoesNotExist:
                pass  # Ignore if permission doesn't exist

            # Try to give the user permission to delete products (fallback)
            try:
                permission = Permission.objects.get(
                                                    codename='delete_products',
                                                    content_type__app_label='eCommerce'
                                                    )
                user.user_permissions.add(permission)
            except Permission.DoesNotExist:
                pass  # Ignore if permission doesn't exist

            # Try to give the user permission to view products (fallback)
            try:
                permission = Permission.objects.get(
                                                    codename='view_products',
                                                    content_type__app_label='eCommerce'
                                                    )
                user.user_permissions.add(permission)
            except Permission.DoesNotExist:
                pass  # Ignore if permission doesn't exist

            # Try to give the user permission to view reviews (fallback)
            try:
                permission = Permission.objects.get(
                                                    codename='view_reviews',
                                                    content_type__app_label='eCommerce'
                                                    )
                user.user_permissions.add(permission)
            except Permission.DoesNotExist:
                pass  # Ignore if permission doesn't exist

        else:
            # Try to add the new user to the 'Buyers' group (if it exists)
            try:
                buyers_group, created = Group.objects.get_or_create(name='Buyers')
                user.groups.add(buyers_group)
            except Group.DoesNotExist:
                pass  # If group doesn't exist, just ignore

            # Try to give the user permission to view storesS
            try:
                permission = Permission.objects.get(
                                                    codename='view_stores',
                                                    content_type__app_label='eCommerce'
                                                    )
                user.user_permissions.add(permission)
            except Permission.DoesNotExist:
                pass  # Ignore if permission doesn't exist

            # Try to give the user permission to view products (fallback)
            try:
                permission = Permission.objects.get(
                                                    codename='view_products',
                                                    content_type__app_label='eCommerce'
                                                    )
                user.user_permissions.add(permission)
            except Permission.DoesNotExist:
                pass  # Ignore if permission doesn't exist

            # Try to give user permission to add products to cart (fallback)
            try:
                permission = Permission.objects.get(
                                                    codename='add_to_cart',
                                                    content_type__app_label='eCommerce'
                                                    )
                user.user_permissions.add(permission)
            except Permission.DoesNotExist:
                pass  # Ignore if permission doesn't exist

            # Try to give user permission to checkout products (fallback)
            try:
                permission = Permission.objects.get(
                                                    codename='checkout',
                                                    content_type__app_label='eCommerce'
                                                    )
                user.user_permissions.add(permission)
            except Permission.DoesNotExist:
                pass  # Ignore if permission doesn't exist

            # Try to give user permission to add reviews
            try:
                permission = Permission.objects.get(
                                                    codename='add_reviews',
                                                    content_type__app_label='eCommerce'
                                                    )
                user.user_permissions.add(permission)
            except Permission.DoesNotExist:
                pass  # Ignore if permission doesn't exist

            # Try to give user permission to view reviews
            try:
                permission = Permission.objects.get(
                                                    codename='view_reviews',
                                                    content_type__app_label='eCommerce'
                                                    )
                user.user_permissions.add(permission)
            except Permission.DoesNotExist:
                pass  # Ignore if permission doesn't exist

        user.save()  # Save all changes to the database

        login(request, user)  # Log the new user in automatically

        # Redirect to welcome page after registration
        return redirect(reverse('grabsomore:welcome'))

    # If user visits registration page, show the registration form
    return render(request, 'grabsomore/register.html')


def change_user_password(username, new_password):
    """
    View to change suer password.

    :param username: username of the user whose password is being changed.
    :param new_password: the new password of the user
    """
    user = User.objects.get(username=username)  # Find user by username

    user.set_password(new_password)  # Set the new password (hashed automatically)

    user.save()  # Save changes to the database


# Logs the user out and redirects to login page
def logout_user(request):
    """
    View to log user out of the application.

    :param request: HTTP request object.
    :return: Redirect to the login page of the app.
    """
    if request.user is not None:
        logout(request)  # Log out the current user
        return HttpResponseRedirect(reverse('grabsomore:login'))


def is_vendor_view(request):
    """
    View to test if the current user is a vendor.

    :param request: HTTP request object.
    :return: True if user is a vendor or False if user is not a vendor.
    """
    is_vendor = request.user.groups.filter(name='Vendors').exists()

    return is_vendor


# Only logged-in users can see the welcome page
@login_required(login_url=reverse_lazy('grabsomore:login'))
def welcome(request):
    """
    View allow logged-in to see welcome page.

    :param request: HTTP request object.
    :return: Render the welcome page template.
    """
    is_vendor = is_vendor_view(request)

    context = {"is_vendor": is_vendor}
    return render(request, 'grabsomore/welcome.html', context=context)  # Show the welcome page


def send_password_reset(request):
    """
    View to to send the password reset email.

    :param request: HTTP request object.
    :return: Render the reset_email_sent confirmation page.
    """
    if request.method == 'POST':
        user_email = request.POST.get('email')
        try:
            user = User.objects.get(email=user_email)  # Find user by email
            reset_url = generate_reset_url(user)  # Generate reset link with token
            email = build_email(user, reset_url)  # Create the email message
            email.send()  # Send the email

            # Show a confirmation page that email was sent
            return render(request, 'grabsomore/reset_email_sent.html', {
                'email': user_email
            })

        except ObjectDoesNotExist:
            # Even if no user found, still show confirmation (to avoid info leaks)
            return render(request, 'grabsomore/reset_email_sent.html', {
                'email': user_email
            })

    # Show the form where user can enter their email
    return render(request, 'grabsomore/request_password_reset.html')


def reset_user_password(request, token):
    """
    View to reset the user password.

    :param request: HTTP request object.
    :param token: the password reset token.
    :return: Render the password reset form template if the password reset token
    is valid and has not expired, else render the template alligned wiith the nature of
    the reset token(invalid/expired).
    """
    hashed_token = sha1(token.encode()).hexdigest()  # Hash the token from URL

    try:
        user_token = ResetToken.objects.get(token=hashed_token)  # Look for token in DB

        # Check if the token expired
        if user_token.expiry_date.replace(tzinfo=None) < datetime.now():
            user_token.delete()  # Delete expired token
            return render(request, 'grabsomore/password_reset_expired.html')
            # Show expired token message

        # Save user ID and token in session to verify next step
        request.session['user_id'] = user_token.user.id
        request.session['reset_token'] = token

        # Show the password reset form
        return render(request, 'grabsomore/password_reset.html', {'token': token})

    except ResetToken.DoesNotExist:
        # Token not found or already used
        return render(request, 'grabsomore/password_reset_invalid.html')


def reset_password(request):
    """
    View to validate the data posted by the user in the password reset form and reset
    the password.

    :param request: HTTP request object.
    :return: Redirect to the login page if the password reset form data is valid,
    else render the login page with error message if the form data was invalid,
    else render the password_reset_expired/invalid template if the reset token is
    ivnalid or has expired. 
    """
    if request.method == 'POST':
        user_id = request.session.get('user_id')
        token = request.session.get('reset_token')
        password = request.POST.get('password')
        password_conf = request.POST.get('password_conf')

        # Check if all required data is present
        if not user_id or not token or not password or not password_conf:
            return render(request, 'grabsomore/password_reset.html', {
                'error': 'Missing fields',
            })

        # Check if passwords match
        if password != password_conf:
            return render(request, 'grabsomore/password_reset.html', {
                'error': 'Passwords do not match.',
            })

        try:
            user = User.objects.get(id=user_id)  # Find user by id
            hashed_token = sha1(token.encode()).hexdigest()
            reset_token = ResetToken.objects.get(token=hashed_token)

            # Check token expiry again (just to be sure)
            if reset_token.expiry_date.replace(tzinfo=None) < datetime.now():
                reset_token.delete()
                return render(request, 'grabsomore/password_reset_expired.html')

            # Update the user's password (hashed securely)
            user.password = make_password(password)
            user.save()

            # Delete the token and clear session info
            reset_token.delete()
            request.session.flush()

            # Redirect user to login page after successful password reset
            return HttpResponseRedirect(reverse('grabsomore:login'))

        except (User.DoesNotExist, ResetToken.DoesNotExist):
            return render(request, 'grabsomore/password_reset_invalid.html')

    # If the page was accessed with GET or any other method, redirect to login page
    return HttpResponseRedirect(reverse('grabsomore:login'))
