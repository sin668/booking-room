import { Alova } from '@/utils/http/alova/index';
import {
  ADMIN_NATIVE_META,
  normalizePageParams,
  toBasicTableResult,
  type AdminPageResponse,
} from '@/api/contracts/admin';

export interface AdminLoginParams {
  username: string;
  password: string;
}

export interface AdminLoginResult {
  access_token: string;
  token_type?: string;
  // 会话有效期（秒），后端 admin_auth 登录响应返回（§7.2）；前端据此存储令牌，不再硬编码第二份常量
  expires_in?: number;
}

export interface AdminPermission {
  label: string;
  value: string;
}

export interface AdminRoleSummary {
  id: string | number;
  name: string;
  code: string;
}

export interface AdminUserInfo {
  id?: string | number;
  username: string;
  nickname?: string;
  email?: string;
  phone?: string | null;
  avatar?: string;
  gender?: string | null;
  birthday?: string | null;
  signature?: string | null;
  username_updated_at?: string | null;
  phone_updated_at?: string | null;
  roles?: AdminRoleSummary[];
  permissions?: AdminPermission[];
}

export interface AdminProfileParams {
  username?: string;
  nickname?: string;
  email?: string;
  avatar?: string;
  gender?: string | null;
  birthday?: string | null;
  signature?: string | null;
}

export interface AdminChangePhoneParams {
  phone: string;
  sms_code: string;
}

export interface AdminChangePhoneResult {
  message: string;
  phone: string;
}

export interface AdminPasswordParams {
  old_password: string;
  new_password: string;
  confirm_password: string;
}

export type UserSource = 'app' | 'admin';
export type UserType = 'super-admin' | 'normal-user';

export interface UserListItem {
  id: string;
  phone: string;
  nickname: string | null;
  user_source: UserSource;
  user_type: UserType;
  membership_level: string;
  username: string | null;
  email: string | null;
  status: string;
  avatar: string | null;
  created_at: string;
  roles: AdminRoleSummary[];
  balance: number;
  points: number;
  booking_count: number;
  coupon_count: number;
}

export interface UserDetail extends UserListItem {
  username: string | null;
  email: string | null;
  balance: number;
  wechat_openid: string | null;
  invite_code: string | null;
  updated_at: string | null;
}

export interface UserListParams {
  user_source?: string;
  keyword?: string;
  status?: string;
  page?: number;
  pageSize?: number;
  page_size?: number;
}

export type UserListResponse = AdminPageResponse<UserListItem>;

export interface UserCreateParams {
  user_source: UserSource;
  user_type?: UserType;
  phone?: string;
  username?: string;
  password: string;
  nickname?: string;
  avatar?: string;
}

export interface UserUpdateParams {
  nickname?: string;
  email?: string;
  avatar?: string;
  balance?: number;
  role_ids?: number[];
  status?: string;
  user_type?: UserType;
}

const nativeMeta = ADMIN_NATIVE_META;

// ── Auth APIs (existing) ──────────────────────────────────────────────

/** @description: 获取用户信息 */
export function getUserInfo() {
  return Alova.Get<AdminUserInfo>('/v1/admin/auth/me', {
    meta: nativeMeta,
  });
}

/** @description: 用户登录 */
export function login(params: AdminLoginParams) {
  return Alova.Post<AdminLoginResult>('/v1/admin/auth/login', params, {
    meta: {
      ...nativeMeta,
      ignoreToken: true,
    },
  });
}

export function updateProfile(params: AdminProfileParams) {
  return Alova.Put<AdminUserInfo>('/v1/admin/auth/profile', params, {
    meta: nativeMeta,
  });
}

export function updatePassword(params: AdminPasswordParams) {
  return Alova.Put('/v1/admin/auth/password', params, {
    meta: nativeMeta,
  });
}

/** @description: 用户修改密码 */
export function changePassword(params: AdminPasswordParams) {
  return updatePassword(params);
}

/** @description: 发送手机号验证码（对接 C 端公共 send-code，验证码可选 captcha） */
export function sendSmsCode(phone: string) {
  return Alova.Post('/v1/auth/send-code', { phone }, {
    meta: {
      ...nativeMeta,
      ignoreToken: true,
    },
  });
}

/** @description: 修改联系电话（需手机验证码校验） */
export function changeAdminPhone(params: AdminChangePhoneParams) {
  return Alova.Patch<AdminChangePhoneResult>('/v1/admin/auth/phone', params, {
    meta: nativeMeta,
  });
}

/** @description: 用户登出 */
export function logout(params) {
  return Alova.Post('/login/logout', {
    params,
  });
}

// ── User Management APIs (new) ────────────────────────────────────────

/** @description: 用户列表，适配 BasicTable 分页结构 */
export async function getUserList(params: UserListParams = {}) {
  const result = await Alova.Get<UserListResponse>('/v1/admin/users', {
    params: normalizePageParams(params),
    meta: nativeMeta,
  });

  return toBasicTableResult(result);
}

/** @description: 用户详情 */
export function getUserDetail(id: string | number) {
  return Alova.Get<UserDetail>(`/v1/admin/users/${id}`, {
    meta: nativeMeta,
  });
}

/** @description: 创建用户 */
export function createUser(data: UserCreateParams) {
  return Alova.Post<UserListItem>('/v1/admin/users', data, {
    meta: nativeMeta,
  });
}

/** @description: 更新用户 */
export function updateUser(id: string | number, data: UserUpdateParams) {
  return Alova.Put<UserListItem>(`/v1/admin/users/${id}`, data, {
    meta: nativeMeta,
  });
}

/** @description: 删除用户 */
export function deleteUser(id: string | number) {
  return Alova.Delete(`/v1/admin/users/${id}`, {
    meta: nativeMeta,
  });
}

/** @description: 重置用户密码 */
export function resetUserPassword(id: string | number, new_password: string) {
  return Alova.Put(
    `/v1/admin/users/${id}/reset-password`,
    { new_password },
    {
      meta: nativeMeta,
    }
  );
}

/** @description: 切换用户状态 */
export function toggleUserStatus(id: string | number, target_status: string) {
  return Alova.Put(
    `/v1/admin/users/${id}/status`,
    { target_status },
    {
      meta: nativeMeta,
    }
  );
}
