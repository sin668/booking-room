<template>
  <n-modal
    v-model:show="showModal"
    :show-icon="false"
    preset="dialog"
    :title="editData ? '编辑轮播图' : '新建轮播图'"
    style="width: 680px"
  >
    <n-form
      ref="formRef"
      :model="formValues"
      :rules="rules"
      label-placement="left"
      :label-width="92"
    >
      <n-form-item label="轮播图片" path="image_url">
        <div class="flex items-start gap-4 w-full">
          <div
            class="w-40 h-24 rounded-lg overflow-hidden border border-gray-200 flex-shrink-0 flex items-center justify-center bg-gray-50"
          >
            <n-image
              v-if="formValues.image_url"
              :src="formValues.image_url"
              width="160"
              height="96"
              object-fit="cover"
              preview-disabled
            />
            <n-text v-else depth="3" class="text-xs">暂无图片</n-text>
          </div>
          <div class="flex-1">
            <n-upload
              :max="1"
              accept="image/*"
              :custom-request="handleUpload"
              :show-file-list="false"
            >
              <n-button secondary type="info" :loading="uploading">上传图片</n-button>
            </n-upload>
            <n-text depth="3" class="text-xs mt-2 block">
              建议尺寸 750×380px，支持 JPG/PNG/WEBP，最大 5MB
            </n-text>
          </div>
        </div>
      </n-form-item>
      <n-form-item label="标题" path="title">
        <n-input
          v-model:value="formValues.title"
          placeholder="请输入轮播图标题"
          :maxlength="100"
          show-count
        />
      </n-form-item>
      <n-form-item label="副标题" path="subtitle">
        <n-input
          v-model:value="formValues.subtitle"
          placeholder="请输入副标题（可选）"
          :maxlength="200"
          show-count
        />
      </n-form-item>
      <n-form-item label="CTA 文案" path="cta_text">
        <n-input
          v-model:value="formValues.cta_text"
          placeholder="如：立即领取（可选）"
          :maxlength="50"
          show-count
        />
      </n-form-item>
      <n-form-item label="跳转类型" path="link_type">
        <n-select
          :value="formValues.link_type"
          :options="linkTypeOptions"
          @update:value="onLinkTypeChange"
        />
      </n-form-item>
      <n-form-item v-if="isClaimCoupon" label="卡券" path="link_value">
        <n-select
          v-model:value="selectedCouponId"
          :options="couponOptions"
          :loading="couponsLoading"
          filterable
          placeholder="请选择要发放的卡券"
        />
      </n-form-item>
      <n-form-item v-else-if="needsLinkValue" label="跳转值" path="link_value">
        <n-input
          v-model:value="formValues.link_value"
          :placeholder="linkValuePlaceholder"
          :maxlength="512"
        />
      </n-form-item>
      <n-form-item label="排序值" path="sort_order">
        <n-input-number v-model:value="formValues.sort_order" :min="0" style="width: 100%" />
      </n-form-item>
      <n-form-item label="上架状态">
        <n-switch v-model:value="formValues.is_active">
          <template #checked>上架</template>
          <template #unchecked>下架</template>
        </n-switch>
      </n-form-item>
    </n-form>

    <template #action>
      <n-space>
        <n-button @click="showModal = false">取消</n-button>
        <n-button type="primary" :loading="formBtnLoading" @click="confirmForm">确定</n-button>
      </n-space>
    </template>
  </n-modal>
</template>

<script setup lang="ts">
  import { computed, reactive, ref, watch } from 'vue';
  import type { FormInst, FormRules, UploadFileInfo } from 'naive-ui';
  import {
    createBanner,
    updateBanner,
    type BannerFormParams,
    type BannerItem,
    type BannerLinkType,
  } from '@/api/banner';
  import { getCouponList } from '@/api/coupon';
  import { uploadImage } from '@/api/upload';

  const props = defineProps<{
    show: boolean;
    editData: BannerItem | null;
  }>();

  const emit = defineEmits<{
    (e: 'update:show', value: boolean): void;
    (e: 'success'): void;
  }>();

  const showModal = computed({
    get: () => props.show,
    set: (value: boolean) => emit('update:show', value),
  });

  const linkTypeOptions: { label: string; value: BannerLinkType }[] = [
    { label: '无跳转', value: 'none' },
    { label: '页面路径', value: 'page' },
    { label: '外部链接', value: 'url' },
    { label: '领取卡券', value: 'claim_coupon' },
  ];

  const defaultValues: BannerFormParams = {
    image_url: '',
    title: '',
    subtitle: '',
    cta_text: '',
    link_type: 'none',
    link_value: '',
    sort_order: 0,
    is_active: true,
  };

  const formRef = ref<FormInst | null>(null);
  const formBtnLoading = ref(false);
  const uploading = ref(false);
  const couponsLoading = ref(false);
  const couponOptions = ref<Array<{ label: string; value: number }>>([]);
  const formValues = reactive<BannerFormParams>({ ...defaultValues });

  const isClaimCoupon = computed(() => formValues.link_type === 'claim_coupon');

  const needsLinkValue = computed(() =>
    ['page', 'url'].includes(formValues.link_type || 'none')
  );

  const selectedCouponId = computed<number | null>({
    get() {
      const value = Number(formValues.link_value);
      return Number.isFinite(value) && value > 0 ? value : null;
    },
    set(value) {
      formValues.link_value = value == null ? '' : String(value);
    },
  });

  const linkValuePlaceholder = computed(() => {
    if (formValues.link_type === 'url') return '请输入外部链接地址';
    return '请输入页面路径，如 /pages-sub/recharge/index?amount=200';
  });

  const rules = computed<FormRules>(() => ({
    image_url: {
      validator() {
        return Boolean(formValues.image_url);
      },
      trigger: ['change'],
      message: '请上传轮播图片',
    },
    title: { required: true, trigger: ['blur', 'input'], message: '请输入标题' },
    link_value: {
      validator() {
        if (isClaimCoupon.value) return Boolean(selectedCouponId.value);
        if (needsLinkValue.value) return Boolean(formValues.link_value?.trim());
        return true;
      },
      trigger: ['blur', 'input', 'change'],
      message: isClaimCoupon.value ? '请选择卡券' : '请输入跳转值',
    },
  }));

  async function loadCouponOptions() {
    if (couponsLoading.value) return;
    couponsLoading.value = true;
    try {
      const result = await getCouponList({
        page: 1,
        page_size: 100,
        is_active: true,
        valid_now: true,
      });
      couponOptions.value = (result.items || []).map((item) => ({
        label: item.description ? `${item.name}（${item.description}）` : item.name,
        value: item.id,
      }));
    } catch {
      couponOptions.value = [];
      window['$message']?.error('卡券列表加载失败');
    } finally {
      couponsLoading.value = false;
    }
  }

  function onLinkTypeChange(value: BannerLinkType) {
    if (value === formValues.link_type) return;
    formValues.link_type = value;
    formValues.link_value = '';
    if (value === 'claim_coupon') {
      void loadCouponOptions();
    }
  }

  watch(
    () => props.show,
    (visible) => {
      if (!visible) return;
      Object.assign(formValues, { ...defaultValues });
      if (props.editData) {
        Object.assign(formValues, {
          image_url: props.editData.image_url,
          title: props.editData.title,
          subtitle: props.editData.subtitle || '',
          cta_text: props.editData.cta_text || '',
          link_type: props.editData.link_type || 'none',
          link_value: props.editData.link_value || '',
          sort_order: props.editData.sort_order,
          is_active: props.editData.is_active,
        });
        if (props.editData.link_type === 'claim_coupon') {
          void loadCouponOptions();
        }
      }
    }
  );

  async function handleUpload({
    file,
    onFinish,
    onError,
  }: {
    file: UploadFileInfo;
    onFinish: () => void;
    onError: () => void;
  }) {
    if (!file.file) {
      onError();
      return;
    }
    uploading.value = true;
    try {
      const result = await uploadImage(file.file, 'common');
      formValues.image_url = result.url;
      onFinish();
    } catch {
      onError();
      window['$message']?.error('上传失败');
    } finally {
      uploading.value = false;
    }
  }

  function buildPayload(): BannerFormParams {
    return {
      image_url: formValues.image_url,
      title: formValues.title.trim(),
      subtitle: formValues.subtitle?.trim() || null,
      cta_text: formValues.cta_text?.trim() || null,
      link_type: formValues.link_type,
      link_value:
        needsLinkValue.value || isClaimCoupon.value
          ? formValues.link_value?.trim() || null
          : null,
      sort_order: formValues.sort_order ?? 0,
      is_active: formValues.is_active,
    };
  }

  function confirmForm() {
    formRef.value?.validate(async (errors) => {
      if (errors) return;
      formBtnLoading.value = true;
      try {
        const payload = buildPayload();
        if (props.editData) {
          await updateBanner(props.editData.id, payload);
        } else {
          await createBanner(payload);
        }
        window['$message'].success('操作成功');
        showModal.value = false;
        emit('success');
      } catch (error) {
        const message = error instanceof Error && error.message ? error.message : '操作失败';
        window['$message'].error(message);
      } finally {
        formBtnLoading.value = false;
      }
    });
  }
</script>
