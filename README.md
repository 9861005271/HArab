# نظام تطوير الهياكل التنظيمية — المرحلة الأولى

نظام لإدخال الهيكل التنظيمي الحالي للجهات الحكومية (إدارة/مديرية/قسم)، توثيق الإجراءات
(دمج/إلغاء/استحداث/تعديل) على كل مكون، وعرض الهيكل كمخطط هرمي تفاعلي.

هذه المرحلة لا تشمل توليد المقترح عبر الذكاء الاصطناعي (RAG/LLM) أو تدفق الاعتماد متعدد
المراحل — تلك نقاط امتداد محجوزة في التصميم (انظر `backend/app/services/llm_provider.py`).

## التشغيل — Backend

يتطلب Python 3.11+ وقاعدة بيانات PostgreSQL.

```bash
cd backend
python -m venv .venv
.venv/Scripts/activate        # Windows
pip install -r requirements.txt
cp .env.example .env          # وعدّل DATABASE_URL حسب بيئتك
alembic upgrade head
python -m app.seed            # ينشئ مستخدم admin أولي: admin@example.gov / ChangeMe123!
uvicorn app.main:app --reload
```

Swagger docs على: http://localhost:8000/docs

### الاختبارات

```bash
cd backend
.venv/Scripts/python.exe -m pytest -q
```

## التشغيل — Frontend

يتطلب Node.js 18+ (لم يتم تثبيته على بيئة التطوير الحالية — التحقق اليدوي مطلوب).

```bash
cd frontend
npm install
npm run dev
```

يفتح على http://localhost:5173، ويتوقع أن الـ backend يعمل على http://localhost:8000.

## أول استخدام

1. سجّل الدخول بحساب admin (`admin@example.gov` / `ChangeMe123!`).
2. من شاشة "إدارة النظام" (تظهر فقط لـ admin): أنشئ جهة حكومية، وأنشئ مستخدم "مختص" مرتبطاً بها.
3. سجّل دخول كمختص، اختر الجهة من شاشة "إدخال الهيكل"، أنشئ نسخة هيكل، وابدأ بإضافة المكونات.
4. وثّق الإجراءات من شاشة "الإجراءات"، وعاين النتيجة في "المخطط التفاعلي".
