import { h } from 'vue';
import { NTag, NImage } from 'naive-ui';
import type { BasicColumn } from '@/components/Table';
import type { BannerItem, BannerLinkType } from '@/api/banner';
import { createDateTimeColumn, createTextColumn } from '@/views/business/shared/tableBuilders';

export const bannerLinkTypeLabels: Record<BannerLinkType, string> = {
  none: '无跳转',
  page: '页面路径',
  room: '自习室',
  url: '外部链接',
  claim_new_user_coupon: '领取新人券',
};

export function formatBannerLinkType(linkType: BannerLinkType | string) {
  return bannerLinkTypeLabels[linkType as BannerLinkType] || linkType;
}

export function buildBannerTableColumns(): BasicColumn<BannerItem>[] {
  return [
    { title: 'ID', key: 'id', width: 70 },
    {
      title: '图片',
      key: 'image_url',
      width: 130,
      render(record) {
        return h(NImage, {
          src: record.image_url,
          width: 96,
          height: 54,
          objectFit: 'cover',
          style: 'border-radius: 6px',
        });
      },
    },
    createTextColumn<BannerItem>('标题', 'title', 180),
    createTextColumn<BannerItem>('副标题', 'subtitle', 180),
    {
      title: '跳转类型',
      key: 'link_type',
      width: 110,
      render(record) {
        return h(
          NTag,
          { type: record.link_type === 'none' ? 'default' : 'info', size: 'small' },
          { default: () => formatBannerLinkType(record.link_type) }
        );
      },
    },
    createTextColumn<BannerItem>('跳转值', 'link_value', 200),
    { title: '排序', key: 'sort_order', width: 80 },
    {
      title: '状态',
      key: 'is_active',
      width: 90,
      render(record) {
        return h(
          NTag,
          { type: record.is_active ? 'success' : 'default', size: 'small' },
          { default: () => (record.is_active ? '已上架' : '已下架') }
        );
      },
    },
    createDateTimeColumn<BannerItem>('更新时间', 'updated_at'),
  ];
}
