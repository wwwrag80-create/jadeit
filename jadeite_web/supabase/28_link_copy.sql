-- ============================================================================
--  جاديت ERP — نسخةٌ صغيرة من رابط المدير في السحابة (الإصدار 2.18.0)
--
--  الرابط يُفتح من جهاز المصنع مباشرةً حين يعمل؛ وحين يكون مطفأً يُفتح من هذه النسخة.
--
--    • نسخةٌ واحدة لكل جهاز: صفحات الرابط مقسومةً أجزاءً (جزءٌ لكل شهر)، وكل رفعٍ يكتب الجزء الجديد مكان القديم
--      ويحذف ما لم يعد مطلوباً — فلا تتراكم نسخٌ أبداً.
--    • مضغوطةٌ ومشفّرة على جهاز المصنع (AES-256-GCM) بمفتاحٍ مشتقٍّ من مفتاح الرابط: لا يقرؤها إلا من يفتح الرابط.
--    • سقفٌ لا يُتجاوز: 1.5 ميجا للجزء، و12 ميجا للحساب كله.
--    • الجدولان مغلقان عن المفتاح العام كلياً (RLS بلا سياسات). الكتابة برمز مزامنة الحساب، والقراءة بعنوانٍ عشوائي
--      الشكل من 64 خانة مشتقٍّ من مفتاح الرابط نفسه.
--
--  إضافةٌ آمنة: جدولان وثلاث دوال جديدة، لا يمسّ شيئاً موجوداً. آمن لإعادة التشغيل. ضمن INSTALL_ALL.sql.
-- ============================================================================

create table if not exists public.link_copy_state (
    rid        text        primary key,
    client_id  uuid        not null references public.tenants(id) on delete cascade,
    device_id  text        not null,
    bytes      integer     not null default 0,
    saved_at   timestamptz,
    seen_at    timestamptz not null default now(),
    read_at    timestamptz,
    constraint link_copy_state_rid check (rid ~ '^[0-9a-f]{64}$')
);
create index if not exists link_copy_state_device on public.link_copy_state (client_id, device_id);

create table if not exists public.link_copy_parts (
    rid        text        not null references public.link_copy_state(rid) on delete cascade,
    part       text        not null,
    fp         text        not null,
    data       bytea       not null,
    saved_at   timestamptz not null default now(),
    primary key (rid, part),
    constraint link_copy_parts_part check (part ~ '^[a-z0-9-]{1,24}$'),
    constraint link_copy_parts_fp   check (fp ~ '^[0-9a-f]{8,40}$'),
    constraint link_copy_parts_size check (octet_length(data) between 1 and 1572864)
);

-- مشفّرةٌ أصلاً فلا تُضغط ثانيةً؛ والمساحة القديمة تُستعمل من جديد سريعاً (الصفوف تُستبدل كل خمس دقائق)
alter table public.link_copy_parts alter column data set storage external;
alter table public.link_copy_parts set (autovacuum_vacuum_scale_factor = 0, autovacuum_vacuum_threshold = 40,
    toast.autovacuum_vacuum_scale_factor = 0, toast.autovacuum_vacuum_threshold = 400);
alter table public.link_copy_state set (autovacuum_vacuum_scale_factor = 0, autovacuum_vacuum_threshold = 200, fillfactor = 50);

comment on table public.link_copy_parts is
    'نسخة رابط المدير المشفّرة: جزءٌ لكل شهر، كل رفعٍ يستبدل الجزء نفسه (2.18.0)';
comment on table public.link_copy_state is
    'نسخة رابط المدير: حجمها ووقتها لكل جهاز (2.18.0)';

alter table public.link_copy_state enable row level security;
alter table public.link_copy_parts enable row level security;
revoke all on table public.link_copy_state, public.link_copy_parts from public, anon, authenticated;
grant select, insert, update, delete on table public.link_copy_state, public.link_copy_parts to service_role;

-- ----------------------------------------------------------------------------
--  جهاز المصنع: يرفع الأجزاء التي تغيّرت [{n الجزء، f بصمته، d محتواه base64}] مكان القديمة؛ وp_keep (إن أُرسلت)
--  قائمة الأجزاء كلها — فيُحذف ما سواها. وبلا أجزاء (null): سؤالٌ صغير «هل يفتح أحدٌ النسخة الآن؟»؛ و[] يسأل عن البصمات أيضاً
--  يرجع: {ok، have بصمات المحفوظ (مع p_keep أو [])، bytes حجمه، db حجم السحابة كلها، read منذ كم ثانية قُرئت} — أو null لرمزٍ خاطئ
-- ----------------------------------------------------------------------------
create or replace function public.link_copy_put(
    p_client_id  uuid,
    p_sync_token uuid,
    p_device_id  text,
    p_rid        text,
    p_parts      jsonb default null,
    p_keep       text[] default null
)
returns jsonb
language plpgsql security definer set search_path = public as $$
declare
    v_dev    text := left(nullif(btrim(coalesce(p_device_id, '')), ''), 128);
    v_status text;
    v_total  bigint;
    v_part   jsonb;
    v_data   bytea;
begin
    if p_client_id is null or p_sync_token is null or v_dev is null or coalesce(p_rid, '') !~ '^[0-9a-f]{64}$'
       or not exists (select 1 from public.tenants t where t.id = p_client_id and t.sync_token = p_sync_token) then
        return null;
    end if;
    select g.out_status into v_status
      from public.client_access_gate(p_client_id, v_dev, null, null, false) g;
    if v_status is distinct from 'ok' then
        return null;
    end if;
    if jsonb_typeof(p_parts) = 'null' then
        p_parts := null;
    end if;
    if exists (select 1 from public.link_copy_state s where s.rid = p_rid and s.client_id <> p_client_id) then
        return null;
    end if;

    if not exists (select 1 from public.link_copy_state s where s.rid = p_rid and s.device_id = v_dev) then
        -- مفتاحٌ جديد أو عنوانٌ جديد: نسخة هذا الجهاز القديمة تُحذف كلها
        delete from public.link_copy_state where client_id = p_client_id and device_id = v_dev and rid <> p_rid;
        delete from public.link_copy_state where seen_at < now() - interval '180 days';
        insert into public.link_copy_state (rid, client_id, device_id) values (p_rid, p_client_id, v_dev)
        on conflict (rid) do update set device_id = excluded.device_id;
    end if;

    if p_parts is not null and jsonb_typeof(p_parts) = 'array' then
        for v_part in select value from jsonb_array_elements(p_parts) limit 60 loop
            v_data := decode(v_part ->> 'd', 'base64');
            insert into public.link_copy_parts as x (rid, part, fp, data)
            values (p_rid, v_part ->> 'n', v_part ->> 'f', v_data)
            on conflict (rid, part) do update set fp = excluded.fp, data = excluded.data, saved_at = now();
        end loop;
    end if;
    if p_keep is not null then
        delete from public.link_copy_parts where rid = p_rid and part <> all (p_keep);
    end if;
    if coalesce(p_parts, '[]'::jsonb) <> '[]'::jsonb or p_keep is not null then
        select coalesce(sum(octet_length(p.data)), 0) into v_total
          from public.link_copy_parts p join public.link_copy_state s on s.rid = p.rid
         where s.client_id = p_client_id;
        if v_total > 12582912 then
            raise exception 'link_copy_full' using errcode = '54000';
        end if;
        update public.link_copy_state
           set bytes = (select coalesce(sum(octet_length(data)), 0) from public.link_copy_parts where rid = p_rid),
               saved_at = case when p_keep is not null then now() else saved_at end, seen_at = now()
         where rid = p_rid;
    else
        update public.link_copy_state set seen_at = now() where rid = p_rid and seen_at < now() - interval '4 minutes';
    end if;

    return (select jsonb_build_object('ok', true, 'bytes', s.bytes,
                'have', case when p_keep is not null or p_parts = '[]'::jsonb then coalesce((
                    select jsonb_object_agg(p.part, p.fp) from public.link_copy_parts p where p.rid = p_rid), '{}'::jsonb) end,
                'db', pg_database_size(current_database()),
                'saved', extract(epoch from s.saved_at)::bigint,
                'read', extract(epoch from now() - s.read_at)::bigint)
              from public.link_copy_state s where s.rid = p_rid);
end $$;

-- ----------------------------------------------------------------------------
--  الجوال: يأخذ الأجزاء التي ليست عنده (p_have: {الجزء: بصمته}) — حتى ميجا ونصف في الطلب والباقي بعده (more)
-- ----------------------------------------------------------------------------
create or replace function public.link_copy_get(p_rid text, p_have jsonb default '{}'::jsonb)
returns jsonb
language plpgsql security definer set search_path = public as $$
declare
    v_state public.link_copy_state;
    v_parts jsonb;
    v_more  boolean;
begin
    if coalesce(p_rid, '') !~ '^[0-9a-f]{64}$' then
        return null;
    end if;
    select * into v_state from public.link_copy_state s where s.rid = p_rid;
    if not found or v_state.saved_at is null then
        return null;
    end if;
    if v_state.read_at is null or v_state.read_at < now() - interval '8 seconds' then
        update public.link_copy_state set read_at = now() where rid = p_rid;
    end if;
    with want as (
        select p.part, p.fp, p.data, p.saved_at,
               sum(octet_length(p.data)) over (order by length(p.part), p.part desc) as run,
               row_number() over (order by length(p.part), p.part desc) as nth
          from public.link_copy_parts p
         where p.rid = p_rid and p.fp is distinct from (coalesce(p_have, '{}'::jsonb) ->> p.part)
    )
    select coalesce(jsonb_agg(jsonb_build_object('n', part, 'f', fp, 's', extract(epoch from saved_at)::bigint, 'd', translate(encode(data, 'base64'), E'\n', ''))
                              order by nth) filter (where nth = 1 or run <= 1572864), '[]'::jsonb),
           coalesce(bool_or(nth > 1 and run > 1572864), false)
      into v_parts, v_more
      from want;
    return jsonb_build_object('at', extract(epoch from v_state.seen_at)::bigint,
        'saved', extract(epoch from v_state.saved_at)::bigint, 'now', extract(epoch from now())::bigint,
        'bytes', v_state.bytes, 'db', pg_database_size(current_database()), 'parts', v_parts, 'more', v_more,
        'keep', (select coalesce(jsonb_agg(p.part), '[]'::jsonb) from public.link_copy_parts p where p.rid = p_rid));
end $$;

revoke all on function public.link_copy_put(uuid, uuid, text, text, jsonb, text[]) from public;
revoke all on function public.link_copy_get(text, jsonb) from public;
grant execute on function public.link_copy_put(uuid, uuid, text, text, jsonb, text[]) to anon, authenticated, service_role;
grant execute on function public.link_copy_get(text, jsonb) to anon, authenticated, service_role;

-- ----------------------------------------------------------------------------
--  برنامج المدير (بمفتاحه وحده): حجم نسخة كل حساب ووقتها، وحجم السحابة كلها
-- ----------------------------------------------------------------------------
create or replace function public.link_copy_usage(p_client_id uuid)
returns jsonb
language sql stable security definer set search_path = public as $$
    select jsonb_build_object('db', pg_database_size(current_database()),
        'bytes', coalesce(sum(s.bytes), 0), 'saved', extract(epoch from max(s.saved_at))::bigint,
        'seen', extract(epoch from max(s.seen_at))::bigint)
      from public.link_copy_state s where s.client_id = p_client_id;
$$;
revoke all on function public.link_copy_usage(uuid) from public, anon, authenticated;
grant execute on function public.link_copy_usage(uuid) to service_role;

notify pgrst, 'reload schema';
