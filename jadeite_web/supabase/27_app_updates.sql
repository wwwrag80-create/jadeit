-- ============================================================================
--  جاديت ERP — نشر تحديث العملاء من برنامج المدير (الإصدار 2.10.0)
--
--  المدير يثبّت حزمته في برنامج المدير ثم يضغط «📢 نشر للعملاء»: تُرفع حزمة العملاء (‎.jup، نحو ميجا)
--  إلى هذا الجدول، فيظهر عند كل عميل إشعار «تحديث جديد» يبقى حتى يثبّته.
--
--    • صفٌّ واحد للعملاء (channel = 'client'): النشر يستبدله — آخر إصدارٍ منشور وحده، فالمساحة ثابتة (~1.5 ميجا).
--    • الحزمة موقّعة على جهاز المدير (ECDSA P-256) بمفتاحٍ يُولَّد هناك ولا يغادره؛ والعميل يتحقق من التوقيع والبصمة
--      قبل أن يلمس شيئاً، ويثبّت مفتاح الناشر أول مرة (فلا يُقبل بعدها تحديثٌ بمفتاحٍ آخر).
--    • الكتابة بمفتاح المدير وحده (service_role) — الجدول مغلق عن المفتاح العام كلياً (RLS بلا سياسات).
--    • القراءة بدالتين لبرنامج العميل برمز مزامنة حسابه: الإصدار المنشور (بلا الحزمة)، ثم الحزمة نفسها.
--
--  إضافةٌ آمنة: جدولٌ ودالتان جديدة، لا يمسّ شيئاً موجوداً. آمن لإعادة التشغيل. ضمن INSTALL_ALL.sql.
-- ============================================================================

create table if not exists public.app_updates (
    channel      text        primary key,
    version      text        not null,
    runtime      integer     not null default 1,
    size         integer     not null,
    sha256       text        not null,
    sig          text        not null,
    pub          text        not null,
    notes        jsonb       not null default '{}'::jsonb,
    data         text        not null,
    published_at timestamptz not null default now(),
    constraint app_updates_channel  check (channel = 'client'),
    constraint app_updates_version  check (version ~ '^[0-9]{1,4}\.[0-9]{1,4}\.[0-9]{1,4}$'),
    constraint app_updates_runtime  check (runtime between 1 and 1000),
    constraint app_updates_size     check (size between 1 and 8388608),
    constraint app_updates_sha256   check (sha256 ~ '^[0-9a-f]{64}$'),
    constraint app_updates_sig      check (sig ~ '^[A-Za-z0-9_-]{86}$'),
    constraint app_updates_pub      check (pub ~ '^[A-Za-z0-9_-]{87}$'),
    constraint app_updates_data     check (length(data) between 1 and 12000000)
);

comment on table public.app_updates is
    'آخر تحديثٍ منشور للعملاء (حزمة ‎.jup موقّعة من برنامج المدير) — صفٌّ واحد يستبدله كل نشر (2.10.0)';

alter table public.app_updates enable row level security;
revoke all on table public.app_updates from public, anon, authenticated;
grant select, insert, update, delete on table public.app_updates to service_role;

-- ----------------------------------------------------------------------------
--  برنامج العميل برمز مزامنة حسابه: الإصدار المنشور ووصفه وتوقيعه — بلا الحزمة (طلبٌ صغير كل نصف ساعة)
-- ----------------------------------------------------------------------------
create or replace function public.app_update_latest(p_client_id uuid, p_sync_token uuid)
returns table (out_version text, out_runtime integer, out_size integer, out_sha256 text, out_sig text,
               out_pub text, out_notes jsonb, out_published_at timestamptz)
language plpgsql stable security definer set search_path = public as $$
begin
    if p_client_id is null or p_sync_token is null or not exists (
            select 1 from public.tenants t where t.id = p_client_id and t.sync_token = p_sync_token) then
        return;
    end if;
    return query
        select u.version, u.runtime, u.size, u.sha256, u.sig, u.pub, u.notes, u.published_at
          from public.app_updates u
         where u.channel = 'client';
end $$;

-- ----------------------------------------------------------------------------
--  والحزمة نفسها (base64) حين يضغط العميل «تثبيت» — للإصدار المنشور الآن وحده
-- ----------------------------------------------------------------------------
create or replace function public.app_update_download(p_client_id uuid, p_sync_token uuid, p_version text)
returns text
language plpgsql stable security definer set search_path = public as $$
declare
    v_data text;
begin
    if p_client_id is null or p_sync_token is null or not exists (
            select 1 from public.tenants t where t.id = p_client_id and t.sync_token = p_sync_token) then
        return null;
    end if;
    select u.data into v_data
      from public.app_updates u
     where u.channel = 'client' and u.version = p_version;
    return v_data;
end $$;

revoke all on function public.app_update_latest(uuid, uuid) from public;
revoke all on function public.app_update_download(uuid, uuid, text) from public;
grant execute on function public.app_update_latest(uuid, uuid) to anon, authenticated, service_role;
grant execute on function public.app_update_download(uuid, uuid, text) to anon, authenticated, service_role;
