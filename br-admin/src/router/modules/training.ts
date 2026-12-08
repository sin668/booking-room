import { RouteRecordRaw } from 'vue-router';
import { Layout } from '@/router/constant';
import { SchoolOutline, IdCardOutline } from '@vicons/ionicons5';
import { renderIcon } from '@/utils/index';

const routes: Array<RouteRecordRaw> = [
  {
    path: '/training',
    name: 'Training',
    redirect: '/training/courses',
    component: Layout,
    meta: {
      title: '培训管理',
      icon: renderIcon(SchoolOutline),
      sort: 3,
    },
    children: [
      {
        path: 'courses',
        name: 'training_courses',
        meta: {
          title: '培训课程',
        },
        component: () => import('@/views/training/courses/index.vue'),
      },
      {
        path: 'courses/edit/:id?',
        name: 'training_course_edit',
        meta: {
          title: '编辑课程',
          hideInMenu: true,
          activeMenu: 'training_courses',
        },
        component: () => import('@/views/training/courses/edit.vue'),
      },
      {
        path: 'courses/schedule/:courseId',
        name: 'training_course_schedule',
        meta: {
          title: '排课管理',
          hideInMenu: true,
          activeMenu: 'training_courses',
        },
        component: () => import('@/views/training/courses/schedule.vue'),
      },
      {
        path: 'teachers',
        name: 'training_teachers',
        meta: {
          title: '老师管理',
        },
        component: () => import('@/views/training/teachers/index.vue'),
      },
      {
        path: 'teachers/edit/:id?',
        name: 'training_teacher_edit',
        meta: {
          title: '编辑老师',
          hideInMenu: true,
          activeMenu: 'training_teachers',
        },
        component: () => import('@/views/training/teachers/edit.vue'),
      },
      {
        path: 'certification-audit',
        name: 'training_certification_audit',
        meta: {
          title: '认证审核',
          icon: renderIcon(IdCardOutline),
        },
        component: () => import('@/views/training/certification-audit/index.vue'),
      },
    ],
  },
];

export default routes;
