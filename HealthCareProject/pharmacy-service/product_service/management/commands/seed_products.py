from django.core.management.base import BaseCommand
from product_service.models import CategoryModel, ProductModel
import uuid

class Command(BaseCommand):
    help = 'Seeds the database with the 12 default healthcare products from the SRS Documentation'

    def handle(self, *args, **kwargs):
        self.stdout.write("Deleting existing data...")
        ProductModel.objects.all().delete()
        CategoryModel.objects.all().delete()

        # Seed Categories
        categories_data = [
            {"slug": "tieu-hoa", "name": "Tiêu hóa", "description": "Thuốc điều trị bệnh đường tiêu hóa"},
            {"slug": "khang-sinh", "name": "Kháng sinh", "description": "Thuốc kháng khuẩn, cần kê đơn"},
            {"slug": "giam-dau", "name": "Giảm đau / Hạ sốt", "description": "Thuốc không cần kê đơn"},
            {"slug": "di-ung", "name": "Dị ứng", "description": "Thuốc kháng histamine"},
            {"slug": "tim-mach", "name": "Tim mạch", "description": "Thuốc điều trị huyết áp, tim"},
            {"slug": "tieu-duong", "name": "Tiểu đường", "description": "Thuốc kiểm soát đường huyết"},
            {"slug": "tpcn", "name": "Thực phẩm chức năng", "description": "Vitamin, probiotic, khoáng chất"}
        ]
        
        cats = {}
        for c in categories_data:
            cat_obj = CategoryModel.objects.create(**c)
            cats[c['slug']] = cat_obj
            
        self.stdout.write("Successfully seeded Categories.")

        # Seed Products (Min 10 as specified)
        products_data = [
            {"code": "MED01", "name": "Omeprazole 20mg", "brand": "Generic", "cat": "tieu-hoa", "price": 45000, "req_rx": False, "tags": ["đau dạ dày", "ợ chua"]},
            {"code": "MED02", "name": "Phosphalugel", "brand": "Pharmatis", "cat": "tieu-hoa", "price": 38000, "req_rx": False, "tags": ["đau dạ dày", "đầy hơi"]},
            {"code": "MED03", "name": "Smecta 3g", "brand": "Ipsen", "cat": "tieu-hoa", "price": 32000, "req_rx": False, "tags": ["tiêu chảy"]},
            {"code": "MED04", "name": "Amoxicillin 500mg", "brand": "Generic", "cat": "khang-sinh", "price": 55000, "req_rx": True, "tags": ["nhiễm khuẩn", "viêm họng"]},
            {"code": "MED05", "name": "Metronidazole 500mg", "brand": "Generic", "cat": "khang-sinh", "price": 28000, "req_rx": True, "tags": ["nhiễm khuẩn ruột"]},
            {"code": "MED06", "name": "Paracetamol 500mg", "brand": "Panadol", "cat": "giam-dau", "price": 18000, "req_rx": False, "tags": ["sốt", "đau đầu", "đau răng"]},
            {"code": "MED07", "name": "Ibuprofen 400mg", "brand": "Generic", "cat": "giam-dau", "price": 35000, "req_rx": False, "tags": ["viêm sưng", "giảm đau mạnh"]},
            {"code": "MED08", "name": "Cetirizine 10mg", "brand": "Zyrtec", "cat": "di-ung", "price": 42000, "req_rx": False, "tags": ["sổ mũi", "phát ban", "dị ứng"]},
            {"code": "MED09", "name": "Amlodipine 5mg", "brand": "Generic", "cat": "tim-mach", "price": 65000, "req_rx": True, "tags": ["huyết áp cao"]},
            {"code": "MED10", "name": "Metformin 500mg", "brand": "Glucophage", "cat": "tieu-duong", "price": 48000, "req_rx": True, "tags": ["tiểu đường tuýp 2"]},
            {"code": "MED11", "name": "Lacidofil (Probiotic)", "brand": "Pharmascience", "cat": "tpcn", "price": 120000, "req_rx": False, "tags": ["rối loạn tiêu hóa", "men tiêu hóa"]},
            {"code": "MED12", "name": "Vitamin C 1000mg", "brand": "C-Sủi", "cat": "tpcn", "price": 85000, "req_rx": False, "tags": ["mệt mỏi", "đề kháng"]}
        ]

        for p in products_data:
            ProductModel.objects.create(
                id=str(uuid.uuid4()),
                product_code=p["code"],
                name=p["name"],
                category_id=cats[p["cat"]].id,
                price=p["price"],
                stock_quantity=100, # Default stock
                requires_prescription=p["req_rx"],
                symptom_tags=p["tags"],
                is_active=True
            )

        self.stdout.write(f"Successfully seeded {len(products_data)} Products matching the report.")
