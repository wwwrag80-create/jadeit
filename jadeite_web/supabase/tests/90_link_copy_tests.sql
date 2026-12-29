-- ============================================================================
--  اختبارات 28_link_copy.sql — نسخة رابط المدير في السحابة:
--    • نسخةٌ واحدة: الرفع يستبدل الجزء نفسه، وما ليس في القائمة يُحذف، ومفتاحٌ جديد يحذف نسخة الجهاز القديمة كلها.
--    • الكتابة برمز المزامنة وحده، والجدولان مغلقان عن المفتاح العام، والقراءة بعنوانها الصحيح وحده وما تغيّر وحده.
--    • السقف: جزءٌ أكبر من 1.5 ميجا يُرفض، وحسابٌ فوق 12 ميجا يُرفض ويبقى المحفوظ كما هو.
--    • 300 رفعٍ متتالٍ: عدد الصفوف والحجم المحسوب ثابتان.
-- ============================================================================
\set ON_ERROR_STOP 1
set client_min_messages = warning;

\i supabase/28_link_copy.sql
\i supabase/28_link_copy.sql

insert into public.tenants(id, business_name) values
    ('90909090-9090-4090-8090-909090909090', 'مصنع النسخة'), ('90909090-9090-4090-8090-909090909091', 'مصنع آخر')
on conflict do nothing;
insert into public.clients (client_id, username, password_hash, business_name, can_edit, is_active)
values ('90909090-9090-4090-8090-909090909090', 'factory_copy', encode(sha256('pw-c'::bytea), 'hex'), 'مصنع النسخة', true, true),
       ('90909090-9090-4090-8090-909090909091', 'factory_othr', encode(sha256('pw-o'::bytea), 'hex'), 'مصنع آخر', true, true)
on conflict do nothing;

do $$
declare
    r     record;
    tok   uuid;  tok2 uuid;
    cid   uuid := '90909090-9090-4090-8090-909090909090';
    cid2  uuid := '90909090-9090-4090-8090-909090909091';
    a     text := repeat('a1', 32);
    b     text := repeat('b2', 32);
    j     jsonb;
    n     integer;
    big   text := encode(decode(repeat('41', 1500000), 'hex'), 'base64');
    ok    boolean;
begin
    select * into r from public.client_login_v2('factory_copy', encode(sha256('pw-c'::bytea), 'hex'), 'pc-C', 'جهاز', '2.18.0');
    tok := r.out_sync_token;
    select * into r from public.client_login_v2('factory_othr', encode(sha256('pw-o'::bytea), 'hex'), 'pc-O', 'جهاز', '2.18.0');
    tok2 := r.out_sync_token;

    assert public.link_copy_get(a) is null, 'لا نسخة بعد';
    assert public.link_copy_put(cid, gen_random_uuid(), 'pc-C', a) is null, 'رمزٌ خاطئ: لا شيء';
    assert public.link_copy_put(cid, null, 'pc-C', a) is null and public.link_copy_put(cid, tok, 'pc-C', 'xyz') is null;
    assert public.link_copy_put(cid, tok, '', a) is null, 'بلا جهاز: لا شيء';

    j := public.link_copy_put(cid, tok, 'pc-C', a);
    assert (j ->> 'ok')::boolean and j -> 'have' = 'null'::jsonb and length(j::text) < 140, 'السؤال الصغير صغير';
    j := public.link_copy_put(cid, tok, 'pc-C', a, '[]');
    assert (j ->> 'ok')::boolean and j -> 'have' = '{}'::jsonb and (j ->> 'bytes')::int = 0 and (j ->> 'db')::bigint > 0;
    assert public.link_copy_get(a) is null, 'لم تكتمل نسخةٌ بعد: لا تُقرأ';

    j := public.link_copy_put(cid, tok, 'pc-C', a, '[{"n":"now","f":"aaaaaaaa","d":"QUJD"},{"n":"m2026-11","f":"bbbbbbbb","d":"QUJDRA=="}]');
    assert j -> 'have' = 'null'::jsonb and public.link_copy_get(a) is null, 'منتصف الرفع: لا تُقرأ نسخةٌ أولى ناقصة';
    j := public.link_copy_put(cid, tok, 'pc-C', a, '[{"n":"m2026-12","f":"cccccccc","d":"QQ=="}]', array['now', 'm2026-11', 'm2026-12']);
    assert j -> 'have' = '{"now":"aaaaaaaa","m2026-11":"bbbbbbbb","m2026-12":"cccccccc"}'::jsonb and (j ->> 'bytes')::int = 8, j::text;
    assert j -> 'read' = 'null'::jsonb, 'لم يفتحها أحد';

    j := public.link_copy_get(a);
    assert jsonb_array_length(j -> 'parts') = 3 and not (j ->> 'more')::boolean and (j ->> 'bytes')::int = 8;
    assert j -> 'parts' -> 0 ->> 'n' = 'now' and j -> 'parts' -> 0 ->> 'd' = 'QUJD', 'الأهم أولاً: ' || (j -> 'parts')::text;
    assert j -> 'parts' -> 1 ->> 'n' = 'm2026-12', 'ثم الأحدث';
    j := public.link_copy_get(a, '{"now":"aaaaaaaa","m2026-11":"bbbbbbbb","m2026-12":"old00000"}');
    assert jsonb_array_length(j -> 'parts') = 1 and j -> 'parts' -> 0 ->> 'n' = 'm2026-12', 'ما تغيّر وحده';
    assert public.link_copy_get(b) is null and public.link_copy_get('') is null and public.link_copy_get(null) is null;
    j := public.link_copy_put(cid, tok, 'pc-C', a);
    assert (j ->> 'read')::int between 0 and 5, 'الجهاز يعرف أن أحداً يفتحها الآن';

    -- نسخةٌ واحدة دائماً: 300 رفع
    for i in 1..300 loop
        perform public.link_copy_put(cid, tok, 'pc-C', a, jsonb_build_array(jsonb_build_object('n', 'now', 'f',
            lpad(to_hex(i), 8, '0'), 'd', encode(decode(repeat(lpad(to_hex(i % 256), 2, '0'), 900), 'hex'), 'base64'))), array['now', 'm2026-12']);
    end loop;
    select count(*) into n from public.link_copy_parts where rid = a;
    assert n = 2, 'الجزء القديم (2026-11) حُذف، ولا نسخ متراكمة: ' || n;
    select bytes into n from public.link_copy_state where rid = a;
    assert n = 901, 'الحجم حجم النسخة الأخيرة وحدها: ' || n;

    -- السقف
    ok := false;
    begin
        perform public.link_copy_put(cid, tok, 'pc-C', a, jsonb_build_array(jsonb_build_object('n', 'now', 'f', 'dddddddd', 'd',
            encode(decode(repeat('41', 1600000), 'hex'), 'base64'))));
    exception when check_violation then ok := true;
    end;
    assert ok, 'جزءٌ أكبر من 1.5 ميجا يُرفض';
    ok := false;
    begin
        for i in 1..9 loop
            perform public.link_copy_put(cid, tok, 'pc-C', a, jsonb_build_array(jsonb_build_object('n', 'm20-' || i, 'f', 'dddddddd', 'd', big)));
        end loop;
    exception when others then ok := sqlerrm like '%link_copy_full%';
    end;
    assert ok, 'حسابٌ فوق 12 ميجا يُرفض';
    select bytes into n from public.link_copy_state where rid = a;
    assert n = 901, 'والمحفوظ يبقى كما هو';

    -- أجزاءٌ كبيرة: على دفعات
    for i in 1..3 loop
        perform public.link_copy_put(cid, tok, 'pc-C', a, jsonb_build_array(jsonb_build_object('n', 'm2026-0' || i, 'f', 'dddddddd', 'd', left(big, 1200000))),
            case when i = 3 then array['now', 'm2026-01', 'm2026-02', 'm2026-03'] end);
    end loop;
    n := 0;
    j := '{}';
    loop
        j := public.link_copy_get(a, (select coalesce(jsonb_object_agg(x ->> 'n', x ->> 'f'), '{}') || coalesce(j -> 'h', '{}')
                                        from jsonb_array_elements(j -> 'parts') x)) || jsonb_build_object('h',
             (select coalesce(jsonb_object_agg(x ->> 'n', x ->> 'f'), '{}') || coalesce(j -> 'h', '{}') from jsonb_array_elements(j -> 'parts') x));
        n := n + 1;
        assert length(j::text) < 2600000 and jsonb_array_length(j -> 'parts') >= 1, 'حتى ميجا ونصف في الطلب';
        exit when not (j ->> 'more')::boolean;
    end loop;
    assert n = 3, 'والباقي بعده على دفعات: ' || n;

    -- حسابٌ آخر لا يكتب فوق نسخة غيره
    assert public.link_copy_put(cid2, tok2, 'pc-O', a, '[{"n":"now","f":"eeeeeeee","d":"QQ=="}]', array['now']) is null;
    assert (public.link_copy_put(cid2, tok2, 'pc-O', repeat('c3', 32), '[{"n":"now","f":"eeeeeeee","d":"QQ=="}]', array['now']) ->> 'bytes')::int = 1;

    -- مفتاحٌ جديد للرابط: القديمة تُحذف كلها
    perform public.link_copy_put(cid, tok, 'pc-C', b, '[{"n":"now","f":"eeeeeeee","d":"QQ=="}]', array['now']);
    assert public.link_copy_get(a) is null and public.link_copy_get(b) is not null, 'نسخة المفتاح القديم حُذفت';
    select count(*) into n from public.link_copy_parts p join public.link_copy_state s using (rid) where s.client_id = cid;
    assert n = 1, 'جزءٌ واحد بقي';
    assert (public.link_copy_usage(cid) ->> 'bytes')::int = 1 and (public.link_copy_usage(cid) ->> 'db')::bigint > 0;

    -- حسابٌ موقوف لا يرفع
    update public.clients set is_active = false where client_id = cid;
    assert public.link_copy_put(cid, tok, 'pc-C', b) is null, 'موقوف: لا يرفع';
    update public.clients set is_active = true where client_id = cid;
    -- حذف الحساب يحذف نسخته
    delete from public.tenants where id = cid2;
    assert public.link_copy_get(repeat('c3', 32)) is null, 'حُذف الحساب فحُذفت نسخته';
end $$;

-- المفتاح العام: لا جدول ولا حجم
do $$
declare
    who text; q text; ok boolean;
begin
    foreach who in array array['anon', 'authenticated'] loop
        foreach q in array array['select * from public.link_copy_parts', 'select * from public.link_copy_state',
                                 'delete from public.link_copy_parts', 'select public.link_copy_usage(null)'] loop
            ok := false;
            begin
                execute format('set local role %I', who);
                execute q;
            exception when insufficient_privilege then ok := true;
            end;
            reset role;
            assert ok, who || ' يجب أن يُمنع من: ' || q;
        end loop;
    end loop;
end $$;
select '✔ نسخة رابط المدير في السحابة' as النتيجة;
