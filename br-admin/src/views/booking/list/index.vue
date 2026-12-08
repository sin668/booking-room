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
        :row-key="(row: BookingItem) => row.id"
        :row-class-name="(row: BookingItem) => (row.readonly ? 'readonly-row' : '')"
        :actionColumn="actionColumn"
        :scroll-x="1640"
        :striped="true"
      />
    </n-card>
    <BookingDetailModal ref="detailModalRef" />
    <ScheduleModal
      v-model:show="showScheduleModal"
      :course-id="scheduleCourseId"
      :course-name="scheduleCourseName"
      @success="actionRef?.reload()"
    />
  </n-flex>
</template>

<script lang="ts" setup>
  import { h, onMounted, reactive, ref } from 'vue';
  import { BasicTable, TableAction } from '@/components/Table';
  import { BasicForm, useForm } from '@/components/Form/index';
  import { cancelBooking, confirmBooking, getBookingList, type BookingItem } from '@/api/booking';
  import { useAdminBusiness } from '@/store/modules/adminBusiness';
  import { toBasicTableResult } from '@/api/contracts/admin';
  import { normalizeDateRange } from '@/views/business/shared/formSchemaBuilders';
  import { buildBookingSearchSchemas, buildBookingTableColumns } from './builders';
  import BookingDetailModal from './BookingDetailModal.vue';
  import ScheduleModal from '@/views/training/courses/ScheduleModal.vue';

  const actionRef = ref();
  const detailModalRef = ref();
  const adminBusinessStore = useAdminBusiness();
  const columns = buildBookingTableColumns();

  const [register, { getFieldsValue, setProps }] = useForm({
    gridProps: { cols: '1 s:1 m:2 l:3 xl:4 2xl:4' },
    labelWidth: 80,
    schemas: buildBookingSearchSchemas([]),
  });

  onMounted(async () => {
    try {
      const roomOptions = await adminBusinessStore.loadRoomOptions();
      await setProps({ schemas: buildBookingSearchSchemas(roomOptions) });
    } catch {
      await setProps({ schemas: buildBookingSearchSchemas([]) });
    }
  });

  const loadDataTable = async (res: any) => {
    const formValues = getFieldsValue();
    const queryParams: Record<string, any> = { ...formValues, ...res };

    queryParams.page_size = queryParams.pageSize;
    delete queryParams.pageSize;

    Object.assign(queryParams, normalizeDateRange(queryParams.dateRange));
    delete queryParams.dateRange;

    if (!queryParams.status) delete queryParams.status;
    if (!queryParams.room_id) delete queryParams.room_id;

    const result = await getBookingList(queryParams);
    return toBasicTableResult(result);
  };

  function handleCancel(record: BookingItem) {
    const isCoursePendingStart =
      record.booking_type === 'course' &&
      (record.status === 'pending_start' || record.status === 'pending_confirm');
    const content = isCoursePendingStart
      ? '确定要取消该课程预约订单吗？取消后将全额退款，并删除对应的排课与课时记录。'
      : '确定要取消该订单吗？取消后将全额退款，不扣费。';
    window['$dialog'].warning({
      title: '确认取消',
      content,
      positiveText: '确认取消',
      negativeText: '返回',
      onPositiveClick: async () => {
        try {
          await cancelBooking(record.id);
          window['$message'].success('订单已取消');
          actionRef.value?.reload();
        } catch {
          window['$message'].error('取消失败');
        }
      },
    });
  }

  function handleConfirm(record: BookingItem) {
    window['$dialog'].info({
      title: '确认订单',
      content: '确认该订单后，将根据当前时间变更为“待开始”或“进行中”。',
      positiveText: '确认',
      negativeText: '返回',
      onPositiveClick: async () => {
        try {
          await confirmBooking(record.id);
          window['$message'].success('订单已确认');
          actionRef.value?.reload();
        } catch {
          window['$message'].error('确认失败');
        }
      },
    });
  }

  function handleView(record: BookingItem) {
    detailModalRef.value?.showModal(record.id);
  }

  // 排课弹窗（与课程管理的排课弹窗一致）
  const showScheduleModal = ref(false);
  const scheduleCourseId = ref<number | null>(null);
  const scheduleCourseName = ref('');

  function handleSchedule(record: BookingItem) {
    if (!record.course_id) return;
    scheduleCourseId.value = record.course_id;
    scheduleCourseName.value = record.course_name || '';
    showScheduleModal.value = true;
  }

  const actionColumn = reactive({
    width: 300,
    title: '操作',
    key: 'action',
    fixed: 'right' as const,
    render(record: BookingItem) {
      // “确认”“取消”直接展示为按钮，不放入“更多”下拉菜单
      const actions: any[] = [
        {
          label: '查看',
          onClick: handleView.bind(null, record),
          auth: ['booking:view'],
        },
      ];
      // 待开始/进行中的课程订单可直接打开课程排课弹窗
      if (
        record.booking_type === 'course' &&
        record.course_id &&
        (record.status === 'pending_start' || record.status === 'in_progress')
      ) {
        actions.push({
          label: '排课',
          onClick: handleSchedule.bind(null, record),
          auth: ['booking:view'],
          disabled: !!record.readonly,
        });
      }
      if (record.status === 'pending_confirm') {
        actions.push({
          label: '确认',
          onClick: handleConfirm.bind(null, record),
          auth: ['booking:cancel'],
          disabled: !!record.readonly,
        });
      }
      // 仅课程预约的待开始订单展示取消按钮（自习室订单不提供取消操作）
      if (
        record.booking_type === 'course' &&
        (record.status === 'pending_start' || record.status === 'pending_confirm')
      ) {
        actions.push({
          label: '取消',
          onClick: handleCancel.bind(null, record),
          auth: ['booking:cancel'],
          disabled: !!record.readonly,
        });
      }
      return h(TableAction as any, {
        style: 'button',
        actions,
      });
    },
  });

  function handleSubmit() {
    actionRef.value?.reload();
  }

  function handleReset() {
    actionRef.value?.reload();
  }
</script>
