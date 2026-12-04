import { h } from 'vue';
import { NTag } from 'naive-ui';
import type { AdminRoleSummary } from '@/api/system/user';

export const columns = [
  {
    title: 'ID',
    key: 'index',
    width: 60,
    render(row, index) {
      return index + 1;
    },
  },
  {
    title: '用户名',
    key: 'username',
    width: 120,
    render(row) {
      return row.username || '-';
    },
  },
  {
    title: '手机号',
    key: 'phone',
    width: 130,
    render(row) {
      return row.phone || '-';
    },
  },
  {
    title: '昵称',
    key: 'nickname',
    width: 120,
    render(row) {
      return row.nickname || '-';
    },
  },
  {
    title: 'VIP',
    key: 'membership_level',
    width: 80,
    render(row) {
      if (!['vip', 'svip'].includes(row.membership_level)) {
        return '否';
      }
      return h(
        NTag,
        {
          size: 'small',
          bordered: true,
          color: {
            color: '#FFF3C4',
            textColor: '#7A4A00',
            borderColor: '#F5CE5B',
          },
        },
        { default: () => 'VIP' }
      );
    },
  },
  {
    title: '用户来源',
    key: 'user_source',
    width: 100,
    render(row) {
      return h(
        NTag,
        {
          type: row.user_source === 'admin' ? 'success' : 'primary',
          size: 'small',
        },
        {
          default: () => (row.user_source === 'admin' ? '后台创建' : 'App注册'),
        }
      );
    },
  },
  {
    title: '用户类型',
    key: 'user_type',
    width: 110,
    render(row) {
      if (row.user_source !== 'admin') return '-';
      const isSuper = row.user_type === 'super-admin';
      return h(
        NTag,
        { type: isSuper ? 'warning' : 'default', size: 'small' },
        { default: () => (isSuper ? '超级管理员' : '普通用户') }
      );
    },
  },
  {
    title: '状态',
    key: 'status',
    width: 80,
    render(row) {
      const map: Record<string, { type: 'success' | 'error' | 'warning'; label: string }> = {
        active: { type: 'success', label: '正常' },
        banned: { type: 'error', label: '封禁' },
        disabled: { type: 'warning', label: '禁用' },
      };
      const cfg = map[row.status] || { type: 'warning', label: row.status };
      return h(NTag, { type: cfg.type, size: 'small' }, { default: () => cfg.label });
    },
  },
  {
    title: '角色',
    key: 'roles',
    width: 160,
    render(row) {
      const roles: AdminRoleSummary[] = row.roles || [];
      if (!roles.length) return '-';
      return h(
        'span',
        {},
        roles.map((r: AdminRoleSummary) =>
          h(NTag, { type: 'info', size: 'small', class: 'mr-1' }, { default: () => r.name })
        )
      );
    },
  },
  {
    title: '钱包余额',
    key: 'balance',
    width: 100,
    render(row) {
      return `¥${row.balance ?? 0}`;
    },
  },
  {
    title: '积分',
    key: 'points',
    width: 80,
  },
  {
    title: '预约数',
    key: 'booking_count',
    width: 80,
  },
  {
    title: '卡券数',
    key: 'coupon_count',
    width: 80,
  },
  {
    title: '注册时间',
    key: 'created_at',
    width: 170,
  },
];
