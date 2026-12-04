<template>
  <n-flex vertical>
    <n-card :bordered="false">
      <BasicForm @register="register" @submit="handleSubmit" @reset="handleReset" />
    </n-card>
    <n-card :bordered="false">
      <BasicTable
        ref="actionRef"
        :columns="columns"
        :request="loadDataTable"
        :row-key="(row: BannerItem) => row.id"
        :actionColumn="actionColumn"
        :scroll-x="1280"
        :striped="true"
      >
        <template #tableTitle>
          <n-button v-permission="{ action: ['banner:create'] }" type="primary" @click="addTable">
            <template #icon>
              <n-icon><PlusOutlined /></n-icon>
            </template>
            新建轮播图
          </n-button>
        </template>
      </BasicTable>

      <BannerEditModal v-model:show="showModal" :editData="editData" @success="handleSuccess" />
    </n-card>
  </n-flex>
</template>

<script setup lang="ts">
  import { h, onMounted, reactive, ref } from 'vue';
  import { PlusOutlined } from '@vicons/antd';
  import { BasicForm, useForm } from '@/components/Form';
  import { BasicTable, TableAction } from '@/components/Table';
  import {
    deleteBanner,
    getBannerList,
    toggleBannerStatus,
    type BannerItem,
  } from '@/api/banner';
  import { getCouponList } from '@/api/coupon';
  import { toBasicTableResult } from '@/api/contracts/admin';
  import { buildBannerTableColumns, setBannerCouponNames } from './columns';
  import BannerEditModal from './BannerEditModal.vue';

  const actionRef = ref();
  const showModal = ref(false);
  const editData = ref<BannerItem | null>(null);
  const columns = buildBannerTableColumns();

  onMounted(async () => {
    try {
      const result = await getCouponList({ page: 1, page_size: 100 });
      setBannerCouponNames(result.items || []);
    } catch {
      // 无卡券查看权限时回退显示卡券 ID
    }
  });

  const [register, { getFieldsValue }] = useForm({
    gridProps: { cols: '1 s:1 m:2 l:3 xl:4 2xl:4' },
    labelWidth: 80,
    schemas: [
      {
        field: 'keyword',
        component: 'NInput',
        label: '关键词',
        componentProps: { placeholder: '搜索标题或副标题' },
      },
      {
        field: 'is_active',
        component: 'NSelect',
        label: '状态',
        componentProps: {
          placeholder: '全部',
          options: [
            { label: '已上架', value: 'true' },
            { label: '已下架', value: 'false' },
          ],
        },
      },
    ],
  });

  const loadDataTable = async (res: any) => {
    const queryParams: Record<string, any> = { ...getFieldsValue(), ...res };
    queryParams.page_size = queryParams.pageSize;
    delete queryParams.pageSize;
    Object.keys(queryParams).forEach((key) => {
      if (queryParams[key] === '' || queryParams[key] === undefined || queryParams[key] === null) {
        delete queryParams[key];
      }
    });
    if (queryParams.is_active !== undefined) {
      queryParams.is_active = queryParams.is_active === 'true';
    }
    const result = await getBannerList(queryParams);
    return toBasicTableResult(result);
  };

  const actionColumn = reactive({
    width: 200,
    title: '操作',
    key: 'action',
    fixed: 'right',
    render(record: BannerItem) {
      return h(TableAction as any, {
        style: 'button',
        actions: [
          {
            label: '编辑',
            onClick: handleEdit.bind(null, record),
            auth: ['banner:update'],
          },
          {
            label: record.is_active ? '下架' : '上架',
            type: record.is_active ? 'warning' : 'success',
            onClick: handleToggleStatus.bind(null, record),
            auth: ['banner:status'],
          },
          {
            label: '删除',
            type: 'error',
            onClick: handleDelete.bind(null, record),
            auth: ['banner:delete'],
          },
        ],
      });
    },
  });

  function addTable() {
    editData.value = null;
    showModal.value = true;
  }

  function handleEdit(record: BannerItem) {
    editData.value = record;
    showModal.value = true;
  }

  function handleDelete(record: BannerItem) {
    window['$dialog'].warning({
      title: '确认删除',
      content: `确定要删除轮播图「${record.title}」吗？`,
      positiveText: '确认删除',
      negativeText: '取消',
      onPositiveClick: async () => {
        try {
          await deleteBanner(record.id);
          window['$message'].success('删除成功');
          reloadTable();
        } catch (error) {
          const message = error instanceof Error && error.message ? error.message : '删除失败';
          window['$message'].error(message);
        }
      },
    });
  }

  function handleToggleStatus(record: BannerItem) {
    toggleBannerStatus(record.id, !record.is_active)
      .then(() => {
        window['$message'].success(record.is_active ? '已下架' : '已上架');
        reloadTable();
      })
      .catch((error) => {
        const message = error instanceof Error && error.message ? error.message : '操作失败';
        window['$message'].error(message);
      });
  }

  function handleSuccess() {
    showModal.value = false;
    reloadTable();
  }

  function handleSubmit() {
    reloadTable();
  }

  function handleReset() {
    reloadTable();
  }

  function reloadTable() {
    actionRef.value?.reload();
  }
</script>
