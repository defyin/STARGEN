/**
 * uploadSlice.ts - 业务逻辑处理
 * 功能：业务逻辑处理，处理相关前端逻辑
 * 创建时间：2024年
 * 依赖：Redux状态管理
 */

import { createSlice, PayloadAction, createSelector } from '@reduxjs/toolkit'; // Redux工具包
import { RootState } from '../store'; // 根状态类型

export interface Attachment {
  fileName: string;
  progress: number;
  status: 'uploading' | 'processing' | 'completed' | 'failed';
  taskId: string;
  id?: string;
  token_count?: number;
}

interface UploadState {
  attachments: Attachment[];
}

const initialState: UploadState = {
  attachments: [],
};

export const uploadSlice = createSlice({
  name: 'upload',
  initialState,
  reducers: {
    addAttachment: (state, action: PayloadAction<Attachment>) => {
      state.attachments.push(action.payload);
    },
    updateAttachment: (
      state,
      action: PayloadAction<{
        taskId: string;
        updates: Partial<Attachment>;
      }>,
    ) => {
      const index = state.attachments.findIndex(
        (att) => att.taskId === action.payload.taskId,
      );
      if (index !== -1) {
        state.attachments[index] = {
          ...state.attachments[index],
          ...action.payload.updates,
        };
      }
    },
    removeAttachment: (state, action: PayloadAction<string>) => {
      state.attachments = state.attachments.filter(
        (att) => att.taskId !== action.payload && att.id !== action.payload,
      );
    },
    clearAttachments: (state) => {
      state.attachments = state.attachments.filter(
        (att) => att.status === 'uploading' || att.status === 'processing',
      );
    },
  },
});

export const {
  addAttachment,
  updateAttachment,
  removeAttachment,
  clearAttachments,
} = uploadSlice.actions;

// 基础选择器：获取所有附件
export const selectAttachments = (state: RootState) => state.upload.attachments;

// 记忆化选择器：获取已完成的附件，避免不必要的重新渲染
export const selectCompletedAttachments = createSelector(
  [selectAttachments], // 输入选择器
  (attachments) => attachments.filter((att) => att.status === 'completed') // 输出函数
);

export default uploadSlice.reducer;
