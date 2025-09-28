/**
 * TokenDebug.tsx - Token调试组件
 * 功能：显示当前token状态，用于调试认证问题
 * 创建时间：2024年
 * 依赖：React框架、Redux状态管理
 */

import { useState } from 'react'; // React状态管理
import { useSelector } from 'react-redux'; // Redux状态管理
import { selectToken, selectUser } from '../preferences/preferenceSlice'; // 状态选择器

export default function TokenDebug() {
  const token = useSelector(selectToken); // 获取当前token
  const user = useSelector(selectUser); // 获取当前用户信息
  const [isVisible, setIsVisible] = useState(false); // 控制显示/隐藏状态

  // 测试API连接
  const testAPI = async () => {
    try {
      const apiHost = import.meta.env.VITE_API_HOST || 'http://127.0.0.1:7091'; // 使用环境变量
      const response = await fetch(`${apiHost}/api/config`, {
        headers: {
          'Authorization': token ? `Bearer ${token}` : '', // 添加认证头
        },
      });
      const data = await response.json(); // 解析响应
      console.log('API Test Result:', { status: response.status, data }); // 打印结果
      alert(`API Test: ${response.status} - ${JSON.stringify(data)}`); // 显示结果
    } catch (error) {
      console.error('API Test Error:', error); // 打印错误
      alert(`API Test Error: ${error}`); // 显示错误
    }
  };

  // 测试上传API
  const testUploadAPI = async () => {
    try {
      const apiHost = import.meta.env.VITE_API_HOST || 'http://127.0.0.1:7091'; // 使用环境变量
      const formData = new FormData(); // 创建表单数据
      formData.append('user', 'admin'); // 添加用户字段
      formData.append('name', 'test-upload'); // 添加名称字段

      // 创建一个测试文件
      const testFile = new File(['test content'], 'test.txt', { type: 'text/plain' }); // 创建测试文件
      formData.append('file', testFile); // 添加文件

      const response = await fetch(`${apiHost}/api/upload`, {
        method: 'POST', // POST方法
        headers: {
          'Authorization': token ? `Bearer ${token}` : '', // 添加认证头
        },
        body: formData, // 发送表单数据
      });

      const data = await response.json(); // 解析响应
      console.log('Upload Test Result:', { status: response.status, data }); // 打印结果
      alert(`Upload Test: ${response.status} - ${JSON.stringify(data)}`); // 显示结果
    } catch (error) {
      console.error('Upload Test Error:', error); // 打印错误
      alert(`Upload Test Error: ${error}`); // 显示错误
    }
  };

  return (
    <div className="fixed bottom-4 right-4 z-40">
      {/* 切换按钮 */}
      {!isVisible && (
        <button
          onClick={() => setIsVisible(true)} // 点击显示调试面板
          className="rounded-full bg-blue-500 p-3 text-white shadow-lg transition hover:bg-blue-600"
          title="显示Token调试信息"
        >
          🔍
        </button>
      )}

      {/* 调试面板 */}
      {isVisible && (
        <div className="max-w-md rounded-lg bg-white p-4 shadow-lg dark:bg-gray-800">
          <div className="mb-2 flex items-center justify-between">
            <h3 className="text-sm font-bold text-gray-800 dark:text-white">🔍 Token Debug</h3>
            <button
              onClick={() => setIsVisible(false)} // 点击隐藏调试面板
              className="rounded text-gray-500 hover:text-gray-700 dark:text-gray-400 dark:hover:text-gray-200"
              title="关闭调试面板"
            >
              ✕
            </button>
          </div>

          {/* Token状态显示 */}
          <div className="mb-2 text-xs">
            <div className="text-gray-600 dark:text-gray-300">
              <strong>Token:</strong> {token ? `${token.substring(0, 20)}...` : 'null'} {/* 显示token前20字符 */}
            </div>
            <div className="text-gray-600 dark:text-gray-300">
              <strong>User:</strong> {user ? user.username : 'null'} {/* 显示用户名 */}
            </div>
            <div className="text-gray-600 dark:text-gray-300">
              <strong>LocalStorage:</strong> {localStorage.getItem('authToken') ? 'exists' : 'null'} {/* 检查localStorage */}
            </div>
          </div>

          {/* 测试按钮 */}
          <div className="flex gap-2">
            <button
              onClick={testAPI} // 点击测试API
              className="rounded bg-blue-500 px-3 py-1 text-xs text-white hover:bg-blue-600"
            >
              Test API
            </button>
            <button
              onClick={testUploadAPI} // 点击测试上传API
              className="rounded bg-green-500 px-3 py-1 text-xs text-white hover:bg-green-600"
            >
              Test Upload
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
