-- ============================================================================
--  اختبارات 27_app_updates.sql — نشر تحديث العملاء:
--    • الجدول مغلق عن المفتاح العام (anon/authenticated): لا قراءة ولا كتابة مباشرة.
--    • صفٌّ واحد للعملاء: النشر يستبدله (المساحة ثابتة)، والقيود ترفض الصيغ الخاطئة.
--    • برنامج العميل برمز مزامنة حسابه: الإصدار المنشور بلا الحزمة، ثم الحزمة للإصدار المنشور وحده.
--    • رمزٌ خاطئ أو بلا رمز: لا شيء. آمن لإعادة التشغيل.
-- ============================================================================
\set ON_ERROR_STOP 1
set client_min_messages = warning;

\i supabase/27_app_updates.sql
\i supabase/27_app_updates.sql

insert into public.tenants(id, business_name) values
    ('89898989-8989-4989-8989-898989898989', 'مصنع التحديث')
on conflict do nothing;
insert into public.clients (client_id, username, password_hash, business_name, can_edit, is_active)
values ('89898989-8989-4989-8989-898989898989', 'factory_upd', encode(sha256('pw-e'::bytea), 'hex'), 'مصنع التحديث', true, true)
on conflict do nothing;

do $$
declare
    r    record;
    tok  uuid;
    cid  uuid := '89898989-8989-4989-8989-898989898989';
    sig  text := repeat('A', 86);
    pub  text := 'B' || repeat('c', 86);
    sha  text := repeat('ab', 32);
    n    integer;
begin
    select * into r from public.client_login_v2('factory_upd', encode(sha256('pw-e'::bytea), 'hex'), 'pc-E', 'جهاز', '2.10.0');
    tok := r.out_sync_token;
    assert r.out_client_id = cid and tok is not null, 'دخول العميل';

    select count(*) into n from public.app_update_latest(cid, tok);
    assert n = 0, 'لا تحديث منشور بعد';
    assert public.app_update_download(cid, tok, '2.10.0') is null;

    -- النشر (برنامج المدير بمفتاحه = service_role)
    insert into public.app_updates (channel, version, runtime, size, sha256, sig, pub, notes, data)
    values ('client', '2.10.0', 1, 3, sha, sig, pub, '{"2.10.0": ["جديد"]}', 'QUJD');

    select * into r from public.app_update_latest(cid, tok);
    assert r.out_version = '2.10.0' and r.out_size = 3 and r.out_sha256 = sha and r.out_sig = sig
           and r.out_pub = pub and r.out_notes -> '2.10.0' ->> 0 = 'جديد', 'العميل يرى الإصدار المنشور ووصفه';
    assert public.app_update_download(cid, tok, '2.10.0') = 'QUJD', 'والحزمة نفسها';
    assert public.app_update_download(cid, tok, '2.09.0') is null, 'إصدارٌ غير المنشور: لا';

    select count(*) into n from public.app_update_latest(cid, gen_random_uuid());
    assert n = 0, 'رمز مزامنة خاطئ: لا شيء';
    select count(*) into n from public.app_update_latest(cid, null);
    assert n = 0, 'بلا رمز: لا شيء';
    assert public.app_update_download(cid, gen_random_uuid(), '2.10.0') is null, 'ولا الحزمة';
    assert public.app_update_download(null, tok, '2.10.0') is null;

    -- النشر التالي يستبدل الصف: آخر إصدارٍ وحده
    insert into public.app_updates (channel, version, runtime, size, sha256, sig, pub, notes, data)
    values ('client', '2.10.1', 1, 4, sha, sig, pub, '{}', 'QUJDRA')
    on conflict (channel) do update set version = excluded.version, size = excluded.size, data = excluded.data,
        published_at = now();
    select count(*) into n from public.app_updates;
    assert n = 1, 'صفٌّ واحد دائماً (المساحة ثابتة)';
    assert (select out_version from public.app_update_latest(cid, tok)) = '2.10.1';
    assert public.app_update_download(cid, tok, '2.10.0') is null, 'القديم لم يعد موجوداً';

    -- القيود
    begin
        insert into public.app_updates (channel, version, size, sha256, sig, pub, data)
        values ('admin', '2.10.0', 3, sha, sig, pub, 'QUJD');
        raise exception 'قناة المدير يجب أن تُرفض';
    exception when check_violation then null;
    end;
    begin
        update public.app_updates set version = '2.10' where channel = 'client';
        raise exception 'إصدارٌ بصيغةٍ خاطئة يجب أن يُرفض';
    exception when check_violation then null;
    end;
    begin
        update public.app_updates set sha256 = 'xyz' where channel = 'client';
        raise exception 'بصمةٌ خاطئة يجب أن تُرفض';
    exception when check_violation then null;
    end;
    begin
        update public.app_updates set sig = 'short' where channel = 'client';
        raise exception 'توقيعٌ بطولٍ خاطئ يجب أن يُرفض';
    exception when check_violation then null;
    end;
end $$;

-- المفتاح العام: لا قراءة ولا كتابة مباشرة للجدول (الحزمة والتوقيع عبر الدالتين برمز المزامنة وحدهما)
begin;
set local role anon;
do $$
begin
    begin
        perform 1 from public.app_updates;
        raise exception 'anon يجب ألا يقرأ الجدول';
    exception when insufficient_privilege then null;
    end;
    begin
        insert into public.app_updates (channel, version, size, sha256, sig, pub, data)
        values ('client', '9.9.9', 1, repeat('0', 64), repeat('A', 86), repeat('B', 87), 'x');
        raise exception 'anon يجب ألا ينشر';
    exception when insufficient_privilege then null;
    end;
    begin
        delete from public.app_updates;
        raise exception 'anon يجب ألا يحذف';
    exception when insufficient_privilege then null;
    end;
end $$;
rollback;

begin;
set local role authenticated;
do $$
begin
    begin
        update public.app_updates set version = '9.9.9';
        raise exception 'authenticated يجب ألا يعدّل';
    exception when insufficient_privilege then null;
    end;
end $$;
rollback;

select 'app_updates: OK' as result;
