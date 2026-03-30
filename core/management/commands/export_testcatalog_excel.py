import pandas as pd
from django.core.management.base import BaseCommand
from core.models import TestCatalog

class Command(BaseCommand):
    help = 'Export TestCatalog data to Excel'

    def handle(self, *args, **kwargs):
        # Query data
        tests = TestCatalog.objects.values('name', 'code')
        
        df = pd.DataFrame(list(tests))
        
        # Export to Excel
        df.to_excel('test_catalog.xlsx', index=False)

        self.stdout.write(self.style.SUCCESS('Excel file created: test_catalog.xlsx'))