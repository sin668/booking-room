import { Alova } from '@/utils/http/alova/index';
import { ADMIN_NATIVE_META } from '@/api/contracts/admin';

export type BannerLinkType = 'none' | 'page' | 'room' | 'url' | 'claim_new_user_coupon';

export interface BannerItem {
  id: number;
  image_url: string;
  title: string;
  subtitle: string | null;
  cta_text: string | null;
  link_type: BannerLinkType;
  link_value: string | null;
  sort_order: number;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface BannerListResult {
  total: number;
  page: number;
  page_size: number;
  items: BannerItem[];
}

export interface BannerListParams {
  page?: number;
  page_size?: number;
  keyword?: string;
  is_active?: boolean;
}

export interface BannerFormParams {
  image_url: string;
  title: string;
  subtitle?: string | null;
  cta_text?: string | null;
  link_type?: BannerLinkType;
  link_value?: string | null;
  sort_order?: number;
  is_active?: boolean;
}

export type BannerUpdateParams = Partial<BannerFormParams>;

export function getBannerList(params?: BannerListParams) {
  return Alova.Get<BannerListResult>('/v1/admin/banners', {
    params,
    meta: ADMIN_NATIVE_META,
  });
}

export function createBanner(data: BannerFormParams) {
  return Alova.Post<BannerItem>('/v1/admin/banners', data, {
    meta: ADMIN_NATIVE_META,
  });
}

export function updateBanner(id: number, data: BannerUpdateParams) {
  return Alova.Put<BannerItem>(`/v1/admin/banners/${id}`, data, {
    meta: ADMIN_NATIVE_META,
  });
}

export function toggleBannerStatus(id: number, is_active: boolean) {
  return Alova.Patch<BannerItem>(
    `/v1/admin/banners/${id}/status`,
    { is_active },
    {
      meta: ADMIN_NATIVE_META,
    }
  );
}

export function deleteBanner(id: number) {
  return Alova.Delete(`/v1/admin/banners/${id}`, {
    meta: ADMIN_NATIVE_META,
  });
}
