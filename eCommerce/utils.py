from django.core.mail import EmailMessage  # Used to create and send emails


def build_checkout_email(user, order_items, total_cost):
    """
    View to build a checkout email.

    :param user: logged-in user.
    :param order_items: the items ordered by the user.
    :param total_cost: the total cost of the products.
    :return: email object for the order details.
    """

    subject = 'Order Confirmation'  # Email subject line

    # Create a string that lists all the items in the order
    items_list = '\n'.join(
        [f"{item['product']} - R{item['subtotal']}" for item in order_items]
        )

    # Email message body, showing the user their order details
    body = f'Hello {user.username},\n\nThank you for your order! Here are the details:\n\n{items_list}\n\nTotal Cost: R{total_cost}\n\nWe appreciate your business!'

    # Create the email object, setting the recipient to the user's email
    # address
    email = EmailMessage(subject, body, to=[user.email])

    return email  # Return the email object so it can be sent later
