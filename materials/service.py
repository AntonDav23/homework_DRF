import stripe

from django.conf import settings

stripe.api_key =settings.STRIPE_SECRET_KEY


def create_stripe_product(name, description):
    """Создает продукт в Stripe."""
    product = stripe.Product.create(
        name=name,
        description=description,
    )
    return product.id

def create_stripe_price(product_id, amount, currency="usd"):
    """Создает цену для продукта в Stripe."""
    price = stripe.Price.create(
        product=product_id,
        unit_amount=int(amount * 100),
        currency=currency,
    )
    return price.id

def create_checkout_session(price_id, success_url, cancel_url):
    """Создает сессию оплаты в Stripe."""
    session = stripe.checkout.Session.create(
        mode="payment",
        line_items=[
            {
                "price": price_id,
                "quantity": 1,
            }
        ],
        success_url=success_url,
        cancel_url=cancel_url,
    )
    return session

def create_product_and_price(name, description, amount):
    """Создает продукт и цену в Stripe."""
    product_id = create_stripe_product(name, description)
    price_id = create_stripe_price(product_id, amount)

    return product_id, price_id
