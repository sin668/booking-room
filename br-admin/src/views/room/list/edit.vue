<template>
  <n-flex vertical>
    <!-- 顶部操作栏 -->
    <n-card :bordered="false">
      <div class="flex items-center justify-between">
        <div class="flex items-center gap-3">
          <n-button text @click="goBack">
            <template #icon
              ><n-icon><ArrowLeftOutlined /></n-icon
            ></template>
          </n-button>
          <h2 class="text-lg font-semibold m-0">{{ isEdit ? '编辑学习室' : '新建学习室' }}</h2>
        </div>
        <n-space>
          <n-button @click="goBack">取消</n-button>
          <n-button type="primary" :loading="saving" @click="handleSave">
            <template #icon
              ><n-icon><SaveOutlined /></n-icon
            ></template>
            保存学习室
          </n-button>
        </n-space>
      </div>
    </n-card>

    <n-spin :show="loading">
      <div class="max-w-3xl mx-auto w-full space-y-4 py-4">
        <n-form
          ref="formRef"
          :model="formValues"
          :rules="rules"
          label-placement="top"
          class="space-y-4"
        >
          <!-- 基本信息 -->
          <n-card :bordered="false" class="shadow-sm">
            <template #header>
              <div class="flex items-center gap-2">
                <n-icon color="#4F6EF7"><InfoCircleOutlined /></n-icon>
                <span class="text-sm font-bold">基本信息</span>
              </div>
            </template>
            <n-grid :cols="2" :x-gap="16">
              <n-form-item-gi :span="2" label="名称" path="name">
                <n-input
                  v-model:value="formValues.name"
                  placeholder="请输入学习室名称"
                  :maxlength="100"
                  show-count
                />
              </n-form-item-gi>
              <n-form-item-gi label="所在城市" path="city_id">
                <n-select
                  v-model:value="formValues.city_id"
                  :options="cityOptions"
                  placeholder="请选择所在城市"
                  clearable
                />
              </n-form-item-gi>
              <n-form-item-gi label="类型" path="room_type">
                <n-select v-model:value="formValues.room_type" :options="roomTypeOptions" />
              </n-form-item-gi>
              <n-form-item-gi label="营业时间" path="business_hours" :show-feedback="false">
                <n-input
                  v-model:value="formValues.business_hours"
                  placeholder="如 08:00-22:00"
                  :maxlength="50"
                />
              </n-form-item-gi>
              <n-form-item-gi label="最低价格" path="min_price" :show-feedback="false">
                <n-input-number
                  v-model:value="formValues.min_price"
                  :min="0"
                  :precision="2"
                  style="width: 100%"
                />
              </n-form-item-gi>
            </n-grid>
            <n-form-item label="学习室标签" :show-feedback="false" class="mt-2">
              <div class="w-full">
                <div class="flex items-start gap-3">
                  <n-text depth="3" class="text-xs flex-shrink-0" style="line-height: 28px">
                    自习室
                  </n-text>
                  <div class="flex flex-wrap gap-2">
                    <n-tag
                      v-for="tag in studyRoomTagPresets"
                      :key="tag"
                      checkable
                      :checked="formValues.tags.includes(tag)"
                      :disabled="isTagDisabled(tag)"
                      @update:checked="(checked) => toggleTag(tag, checked)"
                    >
                      {{ tag }}
                    </n-tag>
                  </div>
                </div>
                <div class="flex items-start gap-3 mt-3">
                  <n-text depth="3" class="text-xs flex-shrink-0" style="line-height: 28px">
                    培训室
                  </n-text>
                  <div class="flex flex-wrap gap-2">
                    <n-tag
                      v-for="tag in trainingRoomTagPresets"
                      :key="tag"
                      checkable
                      :checked="formValues.tags.includes(tag)"
                      :disabled="isTagDisabled(tag)"
                      @update:checked="(checked) => toggleTag(tag, checked)"
                    >
                      {{ tag }}
                    </n-tag>
                  </div>
                </div>
                <div class="flex items-center gap-2 mt-3">
                  <n-input
                    v-model:value="customTagInput"
                    placeholder="输入自定义标签"
                    :maxlength="10"
                    style="width: 220px"
                    @keyup.enter="addCustomTag"
                  />
                  <n-button secondary @click="addCustomTag">添加</n-button>
                  <n-text depth="3" class="text-xs">已选 {{ formValues.tags.length }}/5</n-text>
                </div>
                <div v-if="formValues.tags.length" class="flex flex-wrap gap-2 mt-3">
                  <n-tag
                    v-for="tag in formValues.tags"
                    :key="tag"
                    closable
                    @close="removeTag(tag)"
                  >
                    {{ tag }}
                  </n-tag>
                </div>
                <n-text depth="3" class="text-xs mt-2 block">
                  最多选择 5 个标签，保存后展示在学习室详情页
                </n-text>
              </div>
            </n-form-item>
          </n-card>

          <!-- 地址定位 -->
          <n-card :bordered="false" class="shadow-sm">
            <template #header>
              <div class="flex items-center gap-2">
                <n-icon color="#4F6EF7"><EnvironmentOutlined /></n-icon>
                <span class="text-sm font-bold">地址定位</span>
              </div>
            </template>
            <n-space vertical :size="12">
              <div class="flex items-center gap-3 flex-wrap">
                <n-button v-if="mapKeyConfigured" secondary type="primary" @click="toggleMapPicker">
                  {{ showMapPicker ? '收起地图' : '在地图上选点' }}
                </n-button>
                <n-text v-if="hasCoordinates" depth="3" class="text-xs">
                  已选：{{ formValues.latitude?.toFixed(6) }},
                  {{ formValues.longitude?.toFixed(6) }}
                </n-text>
                <n-text v-else depth="3" class="text-xs">
                  未选点；保存时将按地址自动解析坐标
                </n-text>
                <n-button
                  v-if="hasCoordinates"
                  text
                  type="error"
                  size="small"
                  @click="clearCoordinates"
                >
                  清除坐标
                </n-button>
              </div>
              <n-text v-if="!mapKeyConfigured" depth="3" class="text-xs">
                未配置 VITE_TENCENT_MAP_KEY，地图选点不可用；可只填写地址，由后端自动解析。
              </n-text>
              <div v-if="mapKeyConfigured && showMapPicker" class="map-picker">
                <div class="map-picker-search">
                  <n-input
                    v-model:value="mapKeyword"
                    placeholder="搜索地点（可选）"
                    clearable
                    @keyup.enter="handleMapSearch"
                  />
                  <n-button
                    secondary
                    type="primary"
                    :loading="mapSearching"
                    @click="handleMapSearch"
                  >
                    搜索
                  </n-button>
                </div>
                <div v-if="mapSearchResults.length" class="map-picker-results">
                  <button
                    v-for="(item, index) in mapSearchResults"
                    :key="`${item.title}-${index}`"
                    type="button"
                    class="map-picker-result"
                    @click="selectSearchResult(item)"
                  >
                    <span class="map-picker-result-title">{{ item.title }}</span>
                    <span class="map-picker-result-address">{{ item.address }}</span>
                  </button>
                </div>
                <div ref="mapContainer" class="map-picker-canvas" />
                <n-text v-if="mapStatusText" depth="3" class="text-xs">
                  {{ mapStatusText }}
                </n-text>
                <n-text v-if="searchHint" type="warning" class="text-xs">
                  {{ searchHint }}
                </n-text>
              </div>
              <n-form-item label="地址" path="address">
                <n-input
                  :value="formValues.address"
                  placeholder="点击地图选点自动回填，或手动填写详细地址"
                  :maxlength="255"
                  show-count
                  @update:value="handleAddressChange"
                />
              </n-form-item>
            </n-space>
          </n-card>
        </n-form>

        <!-- 封面图片 -->
        <n-card :bordered="false" class="shadow-sm">
          <template #header>
            <div class="flex items-center gap-2">
              <n-icon color="#4F6EF7"><PictureOutlined /></n-icon>
              <span class="text-sm font-bold">封面图片</span>
            </div>
          </template>
          <div class="flex items-start gap-4">
            <div
              class="w-40 h-28 rounded-lg overflow-hidden border border-gray-200 flex-shrink-0 flex items-center justify-center bg-gray-50"
            >
              <n-image
                v-if="formValues.cover_image"
                :src="formValues.cover_image"
                width="160"
                height="112"
                object-fit="cover"
                preview-disabled
              />
              <n-text v-else depth="3" class="text-xs">暂无封面</n-text>
            </div>
            <div class="flex-1">
              <n-upload
                :max="1"
                accept="image/*"
                :custom-request="handleCoverUpload"
                :show-file-list="false"
              >
                <n-button secondary type="info">上传图片</n-button>
              </n-upload>
              <n-text depth="3" class="text-xs mt-2 block"
                >建议尺寸 750×420px，支持 JPG/PNG 格式，最大 2MB</n-text
              >
            </div>
          </div>
        </n-card>

        <!-- 环境图片 -->
        <n-card :bordered="false" class="shadow-sm">
          <template #header>
            <div class="flex items-center gap-2">
              <n-icon color="#4F6EF7"><FileImageOutlined /></n-icon>
              <span class="text-sm font-bold">环境图片</span>
            </div>
          </template>
          <div class="flex flex-wrap gap-3">
            <div v-for="(image, index) in environmentImages" :key="image" class="env-image-item">
              <n-image :src="image" width="120" height="90" object-fit="cover" preview-disabled />
              <n-button
                class="env-image-remove"
                size="tiny"
                quaternary
                circle
                @click="removeEnvironmentImage(index)"
              >
                <template #icon
                  ><n-icon><CloseOutlined /></n-icon
                ></template>
              </n-button>
            </div>
            <n-upload
              v-if="environmentImages.length < 5"
              :max="1"
              accept="image/*"
              :custom-request="handleEnvironmentUpload"
              :show-file-list="false"
            >
              <div class="env-image-add">
                <n-icon size="20"><PlusOutlined /></n-icon>
                <n-text depth="3" class="text-xs">上传图片</n-text>
              </div>
            </n-upload>
          </div>
          <n-text depth="3" class="text-xs mt-3 block"
            >最多上传 5 张环境图片，当前 {{ environmentImages.length }}/5</n-text
          >
        </n-card>

        <!-- 简介 -->
        <n-card :bordered="false" class="shadow-sm">
          <template #header>
            <div class="flex items-center gap-2">
              <n-icon color="#4F6EF7"><AlignLeftOutlined /></n-icon>
              <span class="text-sm font-bold">简介</span>
            </div>
          </template>
          <n-input
            v-model:value="formValues.description"
            type="textarea"
            placeholder="请输入学习室简介"
            :maxlength="1000"
            show-count
            :rows="4"
          />
        </n-card>

        <!-- 发布设置 -->
        <n-card :bordered="false" class="shadow-sm">
          <template #header>
            <div class="flex items-center gap-2">
              <n-icon color="#4F6EF7"><SettingOutlined /></n-icon>
              <span class="text-sm font-bold">发布设置</span>
            </div>
          </template>
          <div class="flex items-center gap-2">
            <n-switch :value="isPublished" @update:value="handlePublishChange" />
            <n-text depth="3" class="text-xs">{{ isPublished ? '已上架' : '已下架' }}</n-text>
          </div>
        </n-card>
      </div>
    </n-spin>
  </n-flex>
</template>

<script lang="ts" setup>
  import { computed, nextTick, onBeforeUnmount, onMounted, reactive, ref } from 'vue';
  import { useRoute, useRouter } from 'vue-router';
  import type { FormInst, FormRules, UploadFileInfo } from 'naive-ui';
  import {
    ArrowLeftOutlined,
    SaveOutlined,
    InfoCircleOutlined,
    PictureOutlined,
    FileImageOutlined,
    AlignLeftOutlined,
    SettingOutlined,
    CloseOutlined,
    PlusOutlined,
    EnvironmentOutlined,
  } from '@vicons/antd';
  import {
    createRoom,
    getCityList,
    getRoomById,
    reverseRoomGeocode,
    suggestRoomLocations,
    updateRoom,
    type CityItem,
    type RoomMapSuggestion,
    type RoomType,
  } from '@/api/room';
  import { uploadImage } from '@/api/upload';
  import { useTabsViewStore } from '@/store/modules/tabsView';

  interface RoomFormValues {
    name: string;
    address: string;
    latitude: number | null;
    longitude: number | null;
    description: string;
    cover_image: string;
    business_hours: string;
    city_id: number | null;
    room_type: RoomType;
    min_price: number;
    tags: string[];
  }

  const route = useRoute();
  const router = useRouter();
  const tabsViewStore = useTabsViewStore();
  const roomId = computed(() => {
    const id = route.params.id;
    return id ? Number(id) : null;
  });
  const isEdit = computed(() => roomId.value !== null);

  const formRef = ref<FormInst | null>(null);
  const loading = ref(false);
  const saving = ref(false);

  const cityOptions = ref<{ label: string; value: number }[]>([]);
  const roomTypeOptions = [
    { label: '学习室', value: 'study' },
    { label: '培训室', value: 'training' },
    { label: '综合室', value: 'comprehensive' },
  ];

  const formValues = reactive<RoomFormValues>({
    name: '',
    address: '',
    latitude: null,
    longitude: null,
    description: '',
    cover_image: '',
    business_hours: '',
    city_id: null,
    room_type: 'study',
    min_price: 0,
    tags: [],
  });
  const environmentImages = ref<string[]>([]);
  const isPublished = ref(true);

  const MAX_ROOM_TAGS = 5;
  const studyRoomTagPresets = [
    '静音区',
    '键盘区',
    'VIP区',
    '免费WiFi',
    '充电插座',
    '独立书桌',
    '储物柜',
  ];
  const trainingRoomTagPresets = ['1v1', '多媒体', '名师课堂', '小班'];
  const customTagInput = ref('');

  const TENCENT_MAP_KEY = String(import.meta.env.VITE_TENCENT_MAP_KEY || '').trim();
  const mapKeyConfigured = computed(() => Boolean(TENCENT_MAP_KEY));
  const showMapPicker = ref(false);
  const hasCoordinates = computed(
    () => formValues.latitude !== null && formValues.longitude !== null
  );
  const DEFAULT_MAP_CENTER = { latitude: 23.1291, longitude: 113.2644 };
  const MARKER_SRC =
    'data:image/svg+xml;charset=UTF-8,' +
    encodeURIComponent(
      '<svg xmlns="http://www.w3.org/2000/svg" width="25" height="35" viewBox="0 0 25 35"><path fill="#4F6EF7" d="M12.5 0C5.6 0 0 5.6 0 12.5 0 21.9 12.5 35 12.5 35S25 21.9 25 12.5C25 5.6 19.4 0 12.5 0z"/><circle cx="12.5" cy="12.5" r="4.5" fill="#fff"/></svg>'
    );
  const mapContainer = ref<HTMLDivElement | null>(null);
  const mapKeyword = ref('');
  const mapSearchResults = ref<RoomMapSuggestion[]>([]);
  const mapSearching = ref(false);
  const mapStatusText = ref('');
  const searchHint = ref('');
  let mapSdkPromise: Promise<any> | null = null;
  let map2dPromise: Promise<any> | null = null;
  let mapInstance: any = null;
  let markerInstance: any = null;
  // WebGL 不可用时（浏览器关闭硬件加速等）降级到腾讯 2D 版 JS API
  let mapMode: 'gl' | '2d' = 'gl';
  let map2dInstance: any = null;
  let marker2dInstance: any = null;

  const rules: FormRules = {
    name: { required: true, message: '请输入名称', trigger: ['blur', 'input'] },
    address: { required: true, message: '请输入地址', trigger: ['blur', 'input'] },
  };

  onMounted(async () => {
    // 进入编辑页时移除列表 tab，让编辑页接管标签位置
    removeTab((t) => t.name === 'room_list');
    await loadCityOptions();
    if (roomId.value) {
      await loadRoom(roomId.value);
    }
  });

  onBeforeUnmount(() => {
    destroyMap();
  });

  // 安全移除匹配的标签页（仅 splice，不影响导航主流程）
  function removeTab(matcher: (t: any) => boolean) {
    try {
      const idx = tabsViewStore.tabsList.findIndex(matcher);
      if (idx > -1) {
        tabsViewStore.tabsList.splice(idx, 1);
      }
    } catch {
      // 标签清理失败不阻断页面逻辑
    }
  }

  // 返回列表页（参考座位管理 router.back 实现）
  function backToList() {
    // 关闭当前编辑页 tab，返回后标签栏恢复为列表页
    removeTab((t) => t.fullPath === route.fullPath);
    if (window.history.state && window.history.state.back) {
      router.back();
    } else {
      router.push({ name: 'room_list' });
    }
  }

  async function loadCityOptions() {
    try {
      const cities: CityItem[] = await getCityList();
      cityOptions.value = cities.map((city) => ({ label: city.name, value: city.id }));
    } catch {
      // 城市加载失败不阻断编辑
    }
  }

  async function loadRoom(id: number) {
    loading.value = true;
    try {
      const detail = await getRoomById(id);
      formValues.name = detail.name;
      formValues.address = detail.address;
      formValues.latitude = detail.latitude ?? null;
      formValues.longitude = detail.longitude ?? null;
      formValues.description = detail.description ?? '';
      formValues.cover_image = detail.cover_image ?? '';
      formValues.business_hours = detail.business_hours ?? '';
      formValues.city_id = detail.city_id;
      formValues.room_type = detail.room_type;
      formValues.min_price = Number(detail.min_price ?? 0);
      formValues.tags = [...(detail.tags ?? [])];
      environmentImages.value = [...(detail.environment_images ?? [])];
      isPublished.value = detail.status === 'open';
    } catch (error) {
      window['$message']?.error(getReadableError(error, '学习室详情加载失败，请稍后重试'));
    } finally {
      loading.value = false;
    }
  }

  // 封面上传
  async function handleCoverUpload({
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
    try {
      const result = await uploadImage(file.file, 'room-cover');
      formValues.cover_image = result.url;
      onFinish();
    } catch {
      onError();
      window['$message']?.error('上传失败');
    }
  }

  // 环境图片上传
  async function handleEnvironmentUpload({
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
    if (environmentImages.value.length >= 5) {
      onError();
      window['$message']?.warning('最多上传 5 张环境图片');
      return;
    }
    try {
      const result = await uploadImage(file.file, 'room-environment');
      environmentImages.value.push(result.url);
      onFinish();
    } catch {
      onError();
      window['$message']?.error('上传失败');
    }
  }

  function removeEnvironmentImage(index: number) {
    environmentImages.value.splice(index, 1);
  }

  function isTagDisabled(tag: string) {
    return formValues.tags.length >= MAX_ROOM_TAGS && !formValues.tags.includes(tag);
  }

  function toggleTag(tag: string, checked: boolean) {
    if (checked) {
      if (formValues.tags.length >= MAX_ROOM_TAGS) {
        window['$message']?.warning(`最多选择 ${MAX_ROOM_TAGS} 个标签`);
        return;
      }
      if (!formValues.tags.includes(tag)) formValues.tags.push(tag);
    } else {
      removeTag(tag);
    }
  }

  function addCustomTag() {
    const tag = customTagInput.value.trim();
    if (!tag) return;
    if (formValues.tags.includes(tag)) {
      customTagInput.value = '';
      return;
    }
    if (formValues.tags.length >= MAX_ROOM_TAGS) {
      window['$message']?.warning(`最多选择 ${MAX_ROOM_TAGS} 个标签`);
      return;
    }
    formValues.tags.push(tag);
    customTagInput.value = '';
  }

  function removeTag(tag: string) {
    const index = formValues.tags.indexOf(tag);
    if (index > -1) formValues.tags.splice(index, 1);
  }

  // 手动修改地址后旧坐标失效，交由保存时的地理编码重新解析
  function handleAddressChange(value: string) {
    formValues.address = value;
    formValues.latitude = null;
    formValues.longitude = null;
  }

  function clearCoordinates() {
    formValues.latitude = null;
    formValues.longitude = null;
    markerInstance?.setGeometries?.([]);
    marker2dInstance?.setVisible?.(false);
  }

  function loadMapSdk(): Promise<any> {
    const existing = (window as any).TMap;
    if (existing) {
      return Promise.resolve(existing);
    }
    if (!mapSdkPromise) {
      mapSdkPromise = new Promise((resolve, reject) => {
        const script = document.createElement('script');
        script.src = `https://map.qq.com/api/gljs?v=1.exp&libraries=service&key=${encodeURIComponent(
          TENCENT_MAP_KEY
        )}`;
        script.async = true;
        script.onload = () => {
          const sdk = (window as any).TMap;
          if (sdk) {
            resolve(sdk);
          } else {
            reject(new Error('腾讯地图 SDK 加载异常'));
          }
        };
        script.onerror = () => reject(new Error('腾讯地图 SDK 加载失败'));
        document.head.appendChild(script);
      }).catch((error) => {
        mapSdkPromise = null;
        throw error;
      });
    }
    return mapSdkPromise;
  }

  function supportsWebGL(): boolean {
    try {
      const canvas = document.createElement('canvas');
      return Boolean(canvas.getContext('webgl2') || canvas.getContext('webgl'));
    } catch {
      return false;
    }
  }

  function load2dSdk(): Promise<any> {
    const existing = (window as any).qq;
    if (existing?.maps?.Map) {
      return Promise.resolve(existing);
    }
    if (!map2dPromise) {
      map2dPromise = new Promise((resolve, reject) => {
        const callbackName = '__initTencentMap2d';
        const timer = window.setTimeout(
          () => reject(new Error('腾讯地图 2D SDK 加载超时')),
          12000
        );
        (window as any)[callbackName] = () => {
          window.clearTimeout(timer);
          resolve((window as any).qq);
        };
        const script = document.createElement('script');
        script.src = `https://map.qq.com/api/js?v=2.exp&key=${encodeURIComponent(
          TENCENT_MAP_KEY
        )}&callback=${callbackName}`;
        script.async = true;
        script.onerror = () => {
          window.clearTimeout(timer);
          reject(new Error('腾讯地图 2D SDK 加载失败'));
        };
        document.head.appendChild(script);
      }).catch((error) => {
        map2dPromise = null;
        throw error;
      });
    }
    return map2dPromise;
  }

  // 腾讯 WebServiceAPI 不支持 CORS，浏览器直连只能走 JSONP
  let jsonpSeq = 0;
  function tencentJsonp(url: string, params: Record<string, string | number>): Promise<any> {
    return new Promise((resolve, reject) => {
      const callbackName = `__txMapJsonp${++jsonpSeq}`;
      const script = document.createElement('script');
      let timer = 0;
      const cleanup = () => {
        window.clearTimeout(timer);
        delete (window as any)[callbackName];
        script.remove();
      };
      timer = window.setTimeout(() => {
        cleanup();
        reject(new Error('腾讯地图接口请求超时'));
      }, 8000);
      (window as any)[callbackName] = (data: any) => {
        cleanup();
        resolve(data);
      };
      const query = new URLSearchParams();
      Object.entries(params).forEach(([key, value]) => query.set(key, String(value)));
      query.set('output', 'jsonp');
      query.set('callback', callbackName);
      script.src = `${url}?${query.toString()}`;
      script.async = true;
      script.onerror = () => {
        cleanup();
        reject(new Error('腾讯地图接口请求失败'));
      };
      document.head.appendChild(script);
    });
  }

  function toggleMapPicker() {
    showMapPicker.value = !showMapPicker.value;
    if (showMapPicker.value) {
      nextTick(() => initMap());
    } else {
      destroyMap();
    }
  }
  async function initMap() {
    if (!mapContainer.value || mapInstance || map2dInstance) {
      return;
    }
    mapStatusText.value = '地图加载中…';
    if (!supportsWebGL()) {
      await initMap2d();
      return;
    }
    try {
      const sdk = await loadMapSdk();
      const el = mapContainer.value;
      // 等一帧再建图，确保 v-if 插入的容器已完成布局
      await new Promise<void>((resolve) => requestAnimationFrame(() => resolve()));
      if (!el || !el.clientWidth || !el.clientHeight) {
        mapStatusText.value = '地图容器尺寸异常，请收起后重新展开地图';
        return;
      }
      const center = hasCoordinates.value
        ? new sdk.LatLng(Number(formValues.latitude), Number(formValues.longitude))
        : new sdk.LatLng(DEFAULT_MAP_CENTER.latitude, DEFAULT_MAP_CENTER.longitude);
      mapInstance = new sdk.Map(el, {
        center,
        zoom: hasCoordinates.value ? 16 : 12,
        viewMode: '2D',
      });
      try {
        markerInstance = new sdk.MultiMarker({
          map: mapInstance,
          styles: {
            marker: new sdk.MarkerStyle({
              width: 25,
              height: 35,
              anchor: { x: 16, y: 32 },
              src: MARKER_SRC,
            }),
          },
          geometries: hasCoordinates.value
            ? [
                {
                  id: 'target',
                  styleId: 'marker',
                  position: new sdk.LatLng(
                    Number(formValues.latitude),
                    Number(formValues.longitude)
                  ),
                },
              ]
            : [],
        });
      } catch {
        // 标记失败不影响选点，坐标仍可正常回填
      }
      mapInstance.on('click', (event: any) => {
        const latitude = Number(event?.latLng?.getLat?.() ?? event?.latLng?.lat);
        const longitude = Number(event?.latLng?.getLng?.() ?? event?.latLng?.lng);
        if (!Number.isFinite(latitude) || !Number.isFinite(longitude)) {
          return;
        }
        applyMapCoordinates(latitude, longitude);
        mapStatusText.value = '已选坐标，可继续点击地图微调';
        void reverseGeocode(latitude, longitude);
      });
      mapStatusText.value = hasCoordinates.value
        ? '点击地图可重新选点'
        : '点击地图任意位置即可选点';
      window.setTimeout(() => {
        if (mapInstance && mapContainer.value && !mapContainer.value.querySelector('canvas')) {
          mapStatusText.value =
            '地图未能渲染，请确认该 Key 已开通「Web端(JS API)」并配置正确的域名白名单';
        }
      }, 3000);
    } catch (error) {
      const detail = error instanceof Error ? error.message : '';
      destroyMap();
      // GL 版依赖 WebGL，部分浏览器（关闭硬件加速、远程桌面等）取不到绘图上下文
      try {
        await initMap2d();
      } catch {
        destroyMap();
        mapStatusText.value = `地图加载失败：${detail || '请检查 VITE_TENCENT_MAP_KEY 与网络'}`;
      }
    }
  }

  // 2D 版 JS API 不依赖 WebGL，作为 GL 版不可用时的降级方案
  async function initMap2d() {
    const el = mapContainer.value;
    if (!el || map2dInstance) {
      return;
    }
    mapStatusText.value = '地图加载中…';
    const qq = await load2dSdk();
    await new Promise<void>((resolve) => requestAnimationFrame(() => resolve()));
    if (!el.clientWidth || !el.clientHeight) {
      mapStatusText.value = '地图容器尺寸异常，请收起后重新展开地图';
      return;
    }
    el.id = el.id || 'room-map-picker-canvas';
    const center = hasCoordinates.value
      ? new qq.maps.LatLng(Number(formValues.latitude), Number(formValues.longitude))
      : new qq.maps.LatLng(DEFAULT_MAP_CENTER.latitude, DEFAULT_MAP_CENTER.longitude);
    map2dInstance = new qq.maps.Map(el, { center, zoom: hasCoordinates.value ? 16 : 12 });
    mapMode = '2d';
    if (hasCoordinates.value) {
      marker2dInstance = new qq.maps.Marker({
        position: center,
        map: map2dInstance,
      });
    }
    qq.maps.event.addListener(map2dInstance, 'click', (event: any) => {
      const latitude = Number(event?.latLng?.getLat?.());
      const longitude = Number(event?.latLng?.getLng?.());
      if (!Number.isFinite(latitude) || !Number.isFinite(longitude)) {
        return;
      }
      applyMapCoordinates(latitude, longitude);
      mapStatusText.value = '已选坐标，可继续点击地图微调（当前为 2D 地图）';
      void reverseGeocode(latitude, longitude);
    });
    mapStatusText.value = hasCoordinates.value
      ? '点击地图可重新选点（当前为 2D 地图）'
      : '点击地图任意位置即可选点（当前为 2D 地图）';
    window.setTimeout(() => {
      if (map2dInstance && el && !el.querySelector('img, canvas')) {
        mapStatusText.value =
          '地图未能渲染，请确认该 Key 已开通「Web端(JS API)」并配置正确的域名白名单';
      }
    }, 3000);
  }

  function applyMapCoordinates(latitude: number, longitude: number) {
    formValues.latitude = latitude;
    formValues.longitude = longitude;
    if (mapMode === '2d') {
      const qq = (window as any).qq;
      if (!qq?.maps) {
        return;
      }
      const position = new qq.maps.LatLng(latitude, longitude);
      if (marker2dInstance) {
        marker2dInstance.setPosition(position);
        marker2dInstance.setVisible(true);
      } else if (map2dInstance) {
        marker2dInstance = new qq.maps.Marker({ position, map: map2dInstance });
      }
      return;
    }
    const sdk = (window as any).TMap;
    if (sdk && markerInstance) {
      markerInstance.updateGeometries([
        { id: 'target', styleId: 'marker', position: new sdk.LatLng(latitude, longitude) },
      ]);
    }
  }

  // 逆地址解析优先浏览器直连（GL 的 service 模块或 JSONP），失败再走服务端转发
  // key 按域名白名单鉴权时浏览器直连可用；按授权 IP 鉴权时只有服务端请求可用
  async function resolveAddress(
    latitude: number,
    longitude: number
  ): Promise<{ address: string | null; error: string }> {
    const sdk = (window as any).TMap;
    let error = '';
    if (sdk?.service?.Geocoder) {
      try {
        const result = await new sdk.service.Geocoder().getAddress({
          location: new sdk.LatLng(latitude, longitude),
        });
        if (result?.status === 0) {
          const address =
            result?.result?.formatted_addresses?.recommend || result?.result?.address;
          if (address) {
            return { address: String(address), error: '' };
          }
        } else {
          error = describeMapError(result?.status, result?.message);
        }
      } catch (err: any) {
        // 浏览器直连被拒绝时退回服务端转发
        error = describeMapError(err?.status, err?.message);
      }
    } else {
      // 2D 模式没有 service 模块，直接用 WebServiceAPI 的 JSONP 逆解析
      try {
        const data = await tencentJsonp('https://apis.map.qq.com/ws/geocoder/v1/', {
          location: `${latitude},${longitude}`,
          key: TENCENT_MAP_KEY,
        });
        if (data?.status === 0) {
          const address =
            data?.result?.formatted_addresses?.recommend || data?.result?.address;
          if (address) {
            return { address: String(address), error: '' };
          }
        } else {
          error = describeMapError(data?.status, data?.message);
        }
      } catch {
        // 直连失败时继续走服务端转发
      }
    }
    try {
      const result = await reverseRoomGeocode(latitude, longitude);
      if (result?.address) {
        return { address: result.address, error: '' };
      }
    } catch {
      // 服务端转发同样失败，保留浏览器端的失败原因
    }
    return {
      address: null,
      error: error || '该 Key 可能未开启 WebServiceAPI 或今日调用量已达上限',
    };
  }

  async function reverseGeocode(latitude: number, longitude: number) {
    const { address, error } = await resolveAddress(latitude, longitude);
    if (address) {
      formValues.address = address;
      formRef.value?.restoreValidation?.();
    } else {
      mapStatusText.value = `已选坐标；未能解析地址（${error}），可手动填写`;
    }
  }

  function describeMapError(status?: number, message?: string) {
    if (status === 120 || status === 121) {
      return '该 Key 今日调用量已达上限，可点击地图选点或稍后再试';
    }
    if (status === 199) {
      return '该 Key 未开启 WebServiceAPI';
    }
    if (status === 110 || status === 111 || status === 112 || status === 113) {
      return '该 Key 未授权此服务或来源，请检查腾讯位置服务的服务勾选与鉴权方式';
    }
    return message || '';
  }

  async function searchPlaces(
    keyword: string
  ): Promise<{ items: RoomMapSuggestion[]; error: string }> {
    const sdk = (window as any).TMap;
    let sdkError = '';
    if (sdk?.service?.Suggestion) {
      try {
        const result = await new sdk.service.Suggestion({ pageSize: 10 }).getSuggestions({
          keyword,
        });
        if (result?.status === 0) {
          const items = (result?.data || [])
            .map((item: any) => ({
              title: String(item.title || ''),
              address: String(item.address || ''),
              latitude: Number(item.location?.lat),
              longitude: Number(item.location?.lng),
            }))
            .filter(
              (item: RoomMapSuggestion) =>
                item.title && Number.isFinite(item.latitude) && Number.isFinite(item.longitude)
            );
          return { items, error: '' };
        }
        sdkError = describeMapError(result?.status, result?.message);
      } catch (error: any) {
        // 浏览器直连被拒绝时退回服务端转发
        sdkError = describeMapError(error?.status, error?.message);
      }
    } else {
      // 2D 模式没有 service 模块，直接用 WebServiceAPI 的 JSONP 搜索
      try {
        const data = await tencentJsonp('https://apis.map.qq.com/ws/place/v1/suggestion/', {
          keyword,
          key: TENCENT_MAP_KEY,
          page_size: 10,
        });
        if (data?.status === 0) {
          const items = (data?.data || [])
            .map((item: any) => ({
              title: String(item.title || ''),
              address: String(item.address || ''),
              latitude: Number(item.location?.lat),
              longitude: Number(item.location?.lng),
            }))
            .filter(
              (item: RoomMapSuggestion) =>
                item.title && Number.isFinite(item.latitude) && Number.isFinite(item.longitude)
            );
          return { items, error: '' };
        }
        sdkError = describeMapError(data?.status, data?.message);
      } catch {
        // 直连失败时继续走服务端转发
      }
    }
    try {
      const result = await suggestRoomLocations(keyword);
      const items = result?.items || [];
      return { items, error: items.length ? '' : sdkError };
    } catch {
      return { items: [], error: sdkError || '搜索服务暂不可用' };
    }
  }

  async function handleMapSearch() {
    const keyword = mapKeyword.value.trim();
    if (!keyword) {
      return;
    }
    mapSearching.value = true;
    mapSearchResults.value = [];
    searchHint.value = '';
    try {
      const { items, error } = await searchPlaces(keyword);
      mapSearchResults.value = items;
      if (!items.length) {
        searchHint.value = error ? `搜索失败：${error}` : '未找到匹配地点，可直接点击地图选点';
      }
    } finally {
      mapSearching.value = false;
    }
  }

  function selectSearchResult(item: RoomMapSuggestion) {
    const sdk = (window as any).TMap;
    mapSearchResults.value = [];
    mapKeyword.value = item.title;
    applyMapCoordinates(item.latitude, item.longitude);
    if (mapMode === '2d') {
      const qq = (window as any).qq;
      if (qq?.maps && map2dInstance) {
        map2dInstance.setCenter(new qq.maps.LatLng(item.latitude, item.longitude));
        map2dInstance.setZoom(16);
      }
    } else if (sdk) {
      mapInstance?.setCenter?.(new sdk.LatLng(item.latitude, item.longitude));
      mapInstance?.setZoom?.(16);
    }
    if (item.address || item.title) {
      formValues.address = item.address || item.title;
      formRef.value?.restoreValidation?.();
    }
    mapStatusText.value = '已选择搜索结果，可继续点击地图微调';
  }

  function destroyMap() {
    try {
      markerInstance?.setMap?.(null);
      markerInstance?.destroy?.();
      mapInstance?.destroy?.();
    } catch {
      // 忽略地图销毁异常
    }
    try {
      marker2dInstance?.setMap?.(null);
    } catch {
      // 忽略 2D 标记销毁异常
    }
    mapInstance = null;
    markerInstance = null;
    map2dInstance = null;
    marker2dInstance = null;
    mapSearchResults.value = [];
    mapStatusText.value = '';
    searchHint.value = '';
  }

  function handlePublishChange(value: boolean) {
    isPublished.value = value;
  }

  // 保存学习室
  async function handleSave() {
    try {
      await formRef.value?.validate();
    } catch {
      window['$message']?.warning('请检查必填项');
      return;
    }

    saving.value = true;
    let saved = false;
    try {
      const payload = {
        name: formValues.name,
        address: formValues.address,
        latitude: formValues.latitude,
        longitude: formValues.longitude,
        description: formValues.description || '',
        cover_image: formValues.cover_image || '',
        environment_images: environmentImages.value,
        tags: formValues.tags,
        business_hours: formValues.business_hours || '',
        city_id: formValues.city_id,
        room_type: formValues.room_type,
        min_price: formValues.min_price,
        status: isPublished.value ? 'open' : 'closed',
      };
      if (roomId.value) {
        await updateRoom(roomId.value, payload);
        window['$message']?.success('学习室更新成功');
        saved = true;
      } else {
        await createRoom(payload);
        window['$message']?.success('学习室创建成功');
        saved = true;
      }
    } catch (error) {
      window['$message']?.error(getReadableError(error, '保存失败，请检查填写内容'));
    } finally {
      saving.value = false;
    }
    // 保存成功后返回列表页
    if (saved) {
      backToList();
    }
  }

  function getReadableError(error: unknown, fallback: string) {
    if (error instanceof Error && error.message) {
      return error.message;
    }
    return fallback;
  }

  function goBack() {
    backToList();
  }
</script>

<style scoped lang="less">
  .map-picker {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .map-picker-search {
    display: flex;
    gap: 8px;
  }

  .map-picker-results {
    max-height: 180px;
    overflow-y: auto;
    border: 1px solid #e5e7eb;
    border-radius: 0.5rem;
  }

  .map-picker-result {
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    gap: 2px;
    width: 100%;
    padding: 8px 12px;
    border: 0;
    border-bottom: 1px solid #f3f4f6;
    background: #fff;
    text-align: left;
    cursor: pointer;

    &:last-child {
      border-bottom: 0;
    }

    &:hover {
      background: #f5f7ff;
    }
  }

  .map-picker-result-title {
    font-size: 13px;
    color: #111827;
  }

  .map-picker-result-address {
    font-size: 12px;
    color: #9ca3af;
  }

  .map-picker-canvas {
    width: 100%;
    height: 420px;
    border-radius: 0.5rem;
    overflow: hidden;
  }

  .env-image-item {
    position: relative;
    width: 120px;
    height: 90px;
    border-radius: 0.5rem;
    overflow: hidden;
    border: 1px solid #e5e7eb;
  }

  .env-image-remove {
    position: absolute;
    top: 2px;
    right: 2px;
    background: rgba(0, 0, 0, 0.45);
    color: #fff;
  }

  .env-image-add {
    width: 120px;
    height: 90px;
    border: 1px dashed #d1d5db;
    border-radius: 0.5rem;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 4px;
    cursor: pointer;

    &:hover {
      border-color: #4f6ef7;
    }
  }

  .flex {
    display: flex;
  }
  .flex-wrap {
    flex-wrap: wrap;
  }
  .items-center {
    align-items: center;
  }
  .items-start {
    align-items: flex-start;
  }
  .justify-center {
    justify-content: center;
  }
  .justify-between {
    justify-content: space-between;
  }
  .gap-2 {
    gap: 0.5rem;
  }
  .gap-3 {
    gap: 0.75rem;
  }
  .gap-4 {
    gap: 1rem;
  }
  .space-y-4 > * + * {
    margin-top: 1rem;
  }
  .w-full {
    width: 100%;
  }
  .w-40 {
    width: 10rem;
  }
  .h-28 {
    height: 7rem;
  }
  .max-w-3xl {
    max-width: 48rem;
  }
  .mx-auto {
    margin-left: auto;
    margin-right: auto;
  }
  .py-4 {
    padding-top: 1rem;
    padding-bottom: 1rem;
  }
  .mt-3 {
    margin-top: 0.75rem;
  }
  .mt-2 {
    margin-top: 0.5rem;
  }
  .m-0 {
    margin: 0;
  }
  .block {
    display: block;
  }
  .text-xs {
    font-size: 0.75rem;
  }
  .text-sm {
    font-size: 0.875rem;
  }
  .text-lg {
    font-size: 1.125rem;
  }
  .font-semibold {
    font-weight: 600;
  }
  .font-bold {
    font-weight: 700;
  }
  .rounded-lg {
    border-radius: 0.5rem;
  }
  .overflow-hidden {
    overflow: hidden;
  }
  .flex-shrink-0 {
    flex-shrink: 0;
  }
  .flex-1 {
    flex: 1 1 0%;
  }
  .border {
    border-width: 1px;
    border-style: solid;
  }
  .border-gray-200 {
    border-color: #e5e7eb;
  }
  .bg-gray-50 {
    background-color: #f9fafb;
  }
  .shadow-sm {
    box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.05);
  }
</style>
