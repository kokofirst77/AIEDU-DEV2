from django.contrib import admin
from .models import InviteCode


@admin.register(InviteCode)
class InviteCodeAdmin(admin.ModelAdmin):
    list_display    = ('code', 'is_used', 'used_by', 'created_at')
    list_filter     = ('is_used',)
    search_fields   = ('code', 'used_by')
    readonly_fields = ('created_at',)
    actions = ['generate_codes']

    def generate_codes(self, request, queryset):
        for _ in range(5):
            InviteCode.objects.create(code=InviteCode.generate_code())
        self.message_user(request, '초대 코드 5개가 생성되었습니다.')
    generate_codes.short_description = '초대 코드 5개 일괄 생성'
