from decimal import Decimal

from django.core.management.base import BaseCommand

from home.models import Category, Product


class Command(BaseCommand):
    help = 'Seed Peak Atelier categories and flagship dark-luxury products.'

    def handle(self, *args, **options):
        categories_data = [
            ('Footwear', 'footwear', 'Architectural silhouettes in ballistic knit & leather', 1),
            ('Timepieces', 'timepieces', 'Brushed titanium & sapphire horology', 2),
            ('Leather & Carry', 'leather-carry', 'Full-grain Italian calfskin essentials', 3),
            ('Fragrance', 'fragrance', 'Smoked resins, woods, and rare botanicals', 4),
            ('Audio', 'audio', 'Reference acoustic engineering in anodized alloy', 5),
        ]

        cat_map = {}
        for name, slug, tagline, order in categories_data:
            cat, _ = Category.objects.update_or_create(
                slug=slug,
                defaults={'name': name, 'tagline': tagline, 'display_order': order},
            )
            cat_map[slug] = cat

        products_data = [
            {
                'slug': 'apex-obsidian-runner',
                'name': 'Apex Obsidian Runner',
                'category': cat_map['footwear'],
                'subtitle': 'Ballistic Knit & Brushed Gold Sole Accent',
                'description': (
                    'Engineered with a seamless obsidian performance knit upper, dual-density '
                    'carbon-infused midsole, and hand-finished champagne-gold heel stabilizer for '
                    'all-day architectural poise.'
                ),
                'price': Decimal('4499.00'),
                'original_price': Decimal('5999.00'),
                'badge': 'Signature',
                'rating': Decimal('4.9'),
                'review_count': 128,
                'stock': 24,
                'is_featured': True,
                'static_image': 'images/shoes.jpg',
                'specs': {
                    'Upper': 'Breathable 3D Obsidian Technical Knit',
                    'Midsole': 'Dual-Density Nitrogen Foam',
                    'Hardware': 'Brushed Champagne-Gold Eyelets',
                    'Weight': '278g (Single Shoe)',
                },
            },
            {
                'slug': 'chronos-titanium-watch',
                'name': 'Chronos Titanium Watch',
                'category': cat_map['timepieces'],
                'subtitle': 'Grade-5 Matte Titanium & Champagne Bezel',
                'description': (
                    'A minimalist horological instrument carved from bead-blasted titanium with '
                    'an ultra-slim brushed gold bezel, sapphire crystal face, and 14-day smart '
                    'biometric reserve.'
                ),
                'price': Decimal('7999.00'),
                'original_price': Decimal('9499.00'),
                'badge': 'Limited Edition',
                'rating': Decimal('4.9'),
                'review_count': 86,
                'stock': 14,
                'is_featured': True,
                'static_image': 'images/watch.jpg',
                'specs': {
                    'Case': '42mm Matte Obsidian Titanium',
                    'Crystal': 'Anti-Reflective Sapphire Glass',
                    'Battery': 'Up to 14 Days Reserve',
                    'Water Resistance': '5 ATM / 50 Meters',
                },
            },
            {
                'slug': 'atelier-calfskin-tote',
                'name': 'Atelier Calfskin Bag',
                'category': cat_map['leather-carry'],
                'subtitle': 'Structured Full-Grain Leather & Gold Clasp',
                'description': (
                    'Hand-stitched from supple matte-black Italian calfskin with edge-painted '
                    'seams, microsuede interior lining, and a custom milled champagne-gold turn lock.'
                ),
                'price': Decimal('5499.00'),
                'original_price': Decimal('6999.00'),
                'badge': 'Atelier Pick',
                'rating': Decimal('4.8'),
                'review_count': 64,
                'stock': 12,
                'is_featured': True,
                'static_image': 'images/bag.jpg',
                'specs': {
                    'Material': 'Full-Grain Italian Calfskin',
                    'Lining': 'Charcoal Alcantara Microsuede',
                    'Hardware': 'Solid Brushed Brass Clasp',
                    'Dimensions': '28 × 22 × 11 cm',
                },
            },
            {
                'slug': 'nocturne-smoked-oud',
                'name': 'Nocturne Smoked Oud',
                'category': cat_map['fragrance'],
                'subtitle': 'Extrait de Parfum · 100ml Smoked Obsidian',
                'description': (
                    'An intoxicating evening composition opening with Calabrian bergamot and black '
                    'cardamom, settling into aged Assam oud, ambergris, and warm sandalwood.'
                ),
                'price': Decimal('2899.00'),
                'original_price': Decimal('3499.00'),
                'badge': 'Bestseller',
                'rating': Decimal('4.9'),
                'review_count': 210,
                'stock': 35,
                'is_featured': True,
                'static_image': 'images/perfume.jpg',
                'specs': {
                    'Concentration': '32% Extrait de Parfum',
                    'Top Notes': 'Black Cardamom, Bergamot',
                    'Heart & Base': 'Smoked Oud, Ambergris, Sandalwood',
                    'Volume': '100 ml / 3.4 fl. oz.',
                },
            },
            {
                'slug': 'resonance-studio-anc',
                'name': 'Resonance Studio ANC',
                'category': cat_map['audio'],
                'subtitle': 'Planar Wireless Audio · Lambskin Earcups',
                'description': (
                    'Studio-calibrated 45mm planar drivers housed in anodized obsidian aluminum '
                    'with adaptive hybrid noise cancellation and memory-foam lambskin cushions.'
                ),
                'price': Decimal('6499.00'),
                'original_price': Decimal('7999.00'),
                'badge': 'New Arrival',
                'rating': Decimal('4.8'),
                'review_count': 53,
                'stock': 18,
                'is_featured': False,
                'static_image': 'images/headphones.jpg',
                'specs': {
                    'Drivers': '45mm Custom Planar Magnetic',
                    'ANC': 'Adaptive Hybrid (-45 dB)',
                    'Playback': '48 Hours Wireless + USB-C Lossless',
                    'Cushions': 'Perforated Memory Lambskin',
                },
            },
        ]

        for pdata in products_data:
            Product.objects.update_or_create(slug=pdata['slug'], defaults=pdata)

        self.stdout.write(self.style.SUCCESS(f'Seeded {len(cat_map)} categories and {len(products_data)} products.'))
