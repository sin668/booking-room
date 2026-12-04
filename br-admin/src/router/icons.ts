import { renderIcon } from '@/utils/index';
import {
  AppstoreOutlined,
  CalendarOutlined,
  DashboardOutlined,
  GiftOutlined,
  HomeOutlined,
  MenuOutlined,
  PictureOutlined,
  SettingOutlined,
  TeamOutlined,
  ToolOutlined,
  UserOutlined,
  WalletOutlined,
} from '@vicons/antd';
import { SchoolOutline, IdCardOutline } from '@vicons/ionicons5';

//前端路由图标映射表
export const constantRouterIcon = {
  HomeOutlined: renderIcon(HomeOutlined),
  DashboardOutlined: renderIcon(DashboardOutlined),
  SettingOutlined: renderIcon(SettingOutlined),
  MenuOutlined: renderIcon(MenuOutlined),
  TeamOutlined: renderIcon(TeamOutlined),
  UserOutlined: renderIcon(UserOutlined),
  ToolOutlined: renderIcon(ToolOutlined),
  AppstoreOutlined: renderIcon(AppstoreOutlined),
  GiftOutlined: renderIcon(GiftOutlined),
  PictureOutlined: renderIcon(PictureOutlined),
  CalendarOutlined: renderIcon(CalendarOutlined),
  WalletOutlined: renderIcon(WalletOutlined),
  SchoolOutline: renderIcon(SchoolOutline),
  IdCardOutline: renderIcon(IdCardOutline),
};
