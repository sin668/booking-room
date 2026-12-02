<template>
  <n-modal
    :show="showModal"
    :show-icon="false"
    preset="dialog"
    title="管理教室"
    @update:show="(val: boolean) => emit('update:show', val)"
  >
    <n-form label-placement="left" label-width="90" style="margin-top: 8px">
      <n-form-item label="教室名称">
        <n-input :value="room?.name || ''" disabled />
      </n-form-item>
      <n-form-item label="教室数量">
        <n-input-number
          v-model:value="form.classroom_count"
          :min="0"
          style="width: 100%"
          placeholder="请填写培训教室数量"
        />
      </n-form-item>
      <n-form-item label="小班容量">
        <n-input
          v-model:value="form.class_capacity"
          placeholder="如：8-12"
          :maxlength="50"
          show-count
        />
      </n-form-item>
    </n-form>

    <template #action>
      <n-space>
        <n-button @click="() => emit('update:show', false)">取消</n-button>
        <n-button type="info" :loading="formBtnLoading" @click="confirmForm">确定</n-button>
      </n-space>
    </template>
  </n-modal>
</template>

<script lang="ts" setup>
  import { computed, reactive, ref, watch } from 'vue';
  import { updateRoom, type RoomItem } from '@/api/room';

  const props = defineProps<{
    show: boolean;
    room: RoomItem | null;
  }>();

  const emit = defineEmits<{
    (e: 'update:show', value: boolean): void;
    (e: 'success'): void;
  }>();

  const showModal = computed({
    get: () => props.show,
    set: (val: boolean) => emit('update:show', val),
  });

  const formBtnLoading = ref(false);

  const form = reactive<{ classroom_count: number | null; class_capacity: string }>({
    classroom_count: 0,
    class_capacity: '',
  });

  watch(
    () => props.show,
    (val) => {
      if (val) {
        form.classroom_count = props.room?.classroom_count ?? 0;
        form.class_capacity = props.room?.class_capacity || '';
      }
    }
  );

  function confirmForm() {
    if (!props.room) return;
    formBtnLoading.value = true;
    updateRoom(props.room.id, {
      classroom_count: form.classroom_count ?? 0,
      class_capacity: form.class_capacity.trim(),
    })
      .then(() => {
        window['$message'].success('教室信息已更新');
        emit('update:show', false);
        emit('success');
      })
      .catch(() => {
        window['$message'].error('更新失败');
      })
      .finally(() => {
        formBtnLoading.value = false;
      });
  }
</script>
