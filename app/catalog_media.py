"""Mapa estático de ilustraciones para los productos de demostración.

Las imágenes viven en app/static/img/products y se asignan por nombre de
producto. Los productos creados desde el panel de administración usan la
ilustración genérica de respaldo, porque el modelo Product no almacena
imágenes en esta versión del laboratorio.
"""

PRODUCT_MEDIA = {
    "Teclado mecánico": ("keyboard-1.webp", "keyboard-2.webp"),
    "Mouse inalámbrico": ("mouse-1.webp", "mouse-2.webp"),
    "Monitor 24 pulgadas": ("monitor-1.webp", "monitor-2.webp"),
    "Auriculares studio": ("headphones-1.webp", "headphones-2.webp"),
    "Hub USB-C": ("hub-1.webp", "hub-2.webp"),
    "Lámpara de escritorio": ("lamp-1.webp", "lamp-2.webp"),
}

FALLBACK_MEDIA = ("placeholder.webp",)


def product_images(product):
    """Devuelve las imágenes disponibles para un producto.

    Cada elemento contiene el nombre de archivo y un texto alternativo
    descriptivo. Si el producto no está en el mapa estático se usa el
    placeholder local.
    """

    filenames = PRODUCT_MEDIA.get(getattr(product, "name", ""), FALLBACK_MEDIA)
    total = len(filenames)
    return [
        {
            "filename": filename,
            "alt": (
                f"{product.name} — vista {index} de {total}"
                if total > 1
                else f"Imagen de referencia de {product.name}"
            ),
        }
        for index, filename in enumerate(filenames, start=1)
    ]
