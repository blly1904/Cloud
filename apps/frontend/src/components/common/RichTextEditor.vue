<template>
  <div class="rich-editor-wrapper">
    <div v-if="editor" class="editor-toolbar">
      <div class="toolbar-group">
        <t-tooltip content="粗体" placement="bottom">
          <t-button
            variant="text"
            size="small"
            :class="{ 'is-active': editor.isActive('bold') }"
            @click="editor.chain().focus().toggleBold().run()"
          >
            <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><path d="M15.6 10.79c.97-.67 1.65-1.77 1.65-2.79 0-2.26-1.75-4-4-4H7v14h7.04c2.09 0 3.71-1.7 3.71-3.79 0-1.52-.86-2.82-2.15-3.42zM10 6.5h3c.83 0 1.5.67 1.5 1.5s-.67 1.5-1.5 1.5h-3v-3zm3.5 9H10v-3h3.5c.83 0 1.5.67 1.5 1.5s-.67 1.5-1.5 1.5z"/></svg>
          </t-button>
        </t-tooltip>
        <t-tooltip content="斜体" placement="bottom">
          <t-button
            variant="text"
            size="small"
            :class="{ 'is-active': editor.isActive('italic') }"
            @click="editor.chain().focus().toggleItalic().run()"
          >
            <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><path d="M10 4v3h2.21l-3.42 8H6v3h8v-3h-2.21l3.42-8H18V4z"/></svg>
          </t-button>
        </t-tooltip>
        <t-tooltip content="删除线" placement="bottom">
          <t-button
            variant="text"
            size="small"
            :class="{ 'is-active': editor.isActive('strike') }"
            @click="editor.chain().focus().toggleStrike().run()"
          >
            <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><path d="M10 19h4v-3h-4v3zM5 4v3h5v3h4V7h5V4H5zM3 14h18v-2H3v2z"/></svg>
          </t-button>
        </t-tooltip>
        <t-tooltip content="代码" placement="bottom">
          <t-button
            variant="text"
            size="small"
            :class="{ 'is-active': editor.isActive('code') }"
            @click="editor.chain().focus().toggleCode().run()"
          >
            <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><path d="M9.4 16.6L4.8 12l4.6-4.6L8 6l-6 6 6 6 1.4-1.4zm5.2 0l4.6-4.6-4.6-4.6L16 6l6 6-6 6-1.4-1.4z"/></svg>
          </t-button>
        </t-tooltip>
      </div>

      <t-divider layout="vertical" />

      <div class="toolbar-group">
        <t-tooltip content="一级标题" placement="bottom">
          <t-button
            variant="text"
            size="small"
            :class="{ 'is-active': editor.isActive('heading', { level: 1 }) }"
            @click="editor.chain().focus().toggleHeading({ level: 1 }).run()"
          >
            H1
          </t-button>
        </t-tooltip>
        <t-tooltip content="二级标题" placement="bottom">
          <t-button
            variant="text"
            size="small"
            :class="{ 'is-active': editor.isActive('heading', { level: 2 }) }"
            @click="editor.chain().focus().toggleHeading({ level: 2 }).run()"
          >
            H2
          </t-button>
        </t-tooltip>
        <t-tooltip content="三级标题" placement="bottom">
          <t-button
            variant="text"
            size="small"
            :class="{ 'is-active': editor.isActive('heading', { level: 3 }) }"
            @click="editor.chain().focus().toggleHeading({ level: 3 }).run()"
          >
            H3
          </t-button>
        </t-tooltip>
      </div>

      <t-divider layout="vertical" />

      <div class="toolbar-group">
        <t-tooltip content="无序列表" placement="bottom">
          <t-button
            variant="text"
            size="small"
            :class="{ 'is-active': editor.isActive('bulletList') }"
            @click="editor.chain().focus().toggleBulletList().run()"
          >
            <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><path d="M4 10.5c-.83 0-1.5.67-1.5 1.5s.67 1.5 1.5 1.5 1.5-.67 1.5-1.5-.67-1.5-1.5-1.5zm0-6c-.83 0-1.5.67-1.5 1.5S3.17 7.5 4 7.5 5.5 6.83 5.5 6 4.83 4.5 4 4.5zm0 12c-.83 0-1.5.68-1.5 1.5s.68 1.5 1.5 1.5 1.5-.68 1.5-1.5-.67-1.5-1.5-1.5zM7 19h14v-2H7v2zm0-6h14v-2H7v2zm0-8v2h14V5H7z"/></svg>
          </t-button>
        </t-tooltip>
        <t-tooltip content="有序列表" placement="bottom">
          <t-button
            variant="text"
            size="small"
            :class="{ 'is-active': editor.isActive('orderedList') }"
            @click="editor.chain().focus().toggleOrderedList().run()"
          >
            <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><path d="M2 17h2v.5H3v1h1v.5H2v1h3v-4H2v1zm1-9h1V4H2v1h1v3zm-1 3h1.8L2 13.1v.9h3v-1H3.2L5 10.9V10H2v1zm5-6v2h14V5H7zm0 14h14v-2H7v2zm0-6h14v-2H7v2z"/></svg>
          </t-button>
        </t-tooltip>
        <t-tooltip content="引用" placement="bottom">
          <t-button
            variant="text"
            size="small"
            :class="{ 'is-active': editor.isActive('blockquote') }"
            @click="editor.chain().focus().toggleBlockquote().run()"
          >
            <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><path d="M6 17h3l2-4V7H5v6h3zm8 0h3l2-4V7h-6v6h3z"/></svg>
          </t-button>
        </t-tooltip>
        <t-tooltip content="代码块" placement="bottom">
          <t-button
            variant="text"
            size="small"
            :class="{ 'is-active': editor.isActive('codeBlock') }"
            @click="editor.chain().focus().toggleCodeBlock().run()"
          >
            <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><path d="M9.4 16.6L4.8 12l4.6-4.6L8 6l-6 6 6 6 1.4-1.4zm5.2 0l4.6-4.6-4.6-4.6L16 6l6 6-6 6-1.4-1.4z"/><path d="M3 3h18v2H3z"/></svg>
          </t-button>
        </t-tooltip>
      </div>

      <t-divider layout="vertical" />

      <div class="toolbar-group">
        <t-tooltip content="左对齐" placement="bottom">
          <t-button
            variant="text"
            size="small"
            :class="{ 'is-active': editor.isActive({ textAlign: 'left' }) }"
            @click="editor.chain().focus().setTextAlign('left').run()"
          >
            <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><path d="M15 15H3v2h12v-2zm0-8H3v2h12V7zM3 13h18v-2H3v2zm0 8h18v-2H3v2zM3 3v2h18V3H3z"/></svg>
          </t-button>
        </t-tooltip>
        <t-tooltip content="居中" placement="bottom">
          <t-button
            variant="text"
            size="small"
            :class="{ 'is-active': editor.isActive({ textAlign: 'center' }) }"
            @click="editor.chain().focus().setTextAlign('center').run()"
          >
            <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><path d="M7 15v2h10v-2H7zm-4 6h18v-2H3v2zm0-8h18v-2H3v2zm4-6v2h10V7H7zM3 3v2h18V3H3z"/></svg>
          </t-button>
        </t-tooltip>
        <t-tooltip content="右对齐" placement="bottom">
          <t-button
            variant="text"
            size="small"
            :class="{ 'is-active': editor.isActive({ textAlign: 'right' }) }"
            @click="editor.chain().focus().setTextAlign('right').run()"
          >
            <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><path d="M3 21h18v-2H3v2zm6-4h12v-2H9v2zm-6-4h18v-2H3v2zm6-4h12V7H9v2zM3 3v2h18V3H3z"/></svg>
          </t-button>
        </t-tooltip>
      </div>

      <t-divider layout="vertical" />

      <div class="toolbar-group">
        <t-tooltip content="添加链接" placement="bottom">
          <t-button
            variant="text"
            size="small"
            :class="{ 'is-active': editor.isActive('link') }"
            @click="setLink"
          >
            <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><path d="M3.9 12c0-1.71 1.39-3.1 3.1-3.1h4V7H7c-2.76 0-5 2.24-5 5s2.24 5 5 5h4v-1.9H7c-1.71 0-3.1-1.39-3.1-3.1zM8 13h8v-2H8v2zm9-6h-4v1.9h4c1.71 0 3.1 1.39 3.1 3.1s-1.39 3.1-3.1 3.1h-4V17h4c2.76 0 5-2.24 5-5s-2.24-5-5-5z"/></svg>
          </t-button>
        </t-tooltip>
        <t-tooltip content="插入图片" placement="bottom">
          <t-button
            variant="text"
            size="small"
            @click="triggerImageUpload"
          >
            <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><path d="M21 19V5c0-1.1-.9-2-2-2H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2zM8.5 13.5l2.5 3.01L14.5 12l4.5 6H5l3.5-4.5z"/></svg>
          </t-button>
        </t-tooltip>
        <t-tooltip content="分割线" placement="bottom">
          <t-button
            variant="text"
            size="small"
            @click="editor.chain().focus().setHorizontalRule().run()"
          >
            <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><path d="M3 13h2v-2H3v2zm0 4h2v-2H3v2zm0-8h2V7H3v2zm4 4h14v-2H7v2zm0 4h14v-2H7v2zM7 7v2h14V7H7z"/></svg>
          </t-button>
        </t-tooltip>
      </div>

      <t-divider layout="vertical" />

      <div class="toolbar-group">
        <t-tooltip content="撤销" placement="bottom">
          <t-button
            variant="text"
            size="small"
            :disabled="!editor.can().undo()"
            @click="editor.chain().focus().undo().run()"
          >
            <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><path d="M12.5 8c-2.65 0-5.05.99-6.9 2.6L2 7v9h9l-3.62-3.62c1.39-1.16 3.16-1.88 5.12-1.88 3.54 0 6.55 2.31 7.6 5.5l2.37-.78C21.08 11.03 17.15 8 12.5 8z"/></svg>
          </t-button>
        </t-tooltip>
        <t-tooltip content="重做" placement="bottom">
          <t-button
            variant="text"
            size="small"
            :disabled="!editor.can().redo()"
            @click="editor.chain().focus().redo().run()"
          >
            <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><path d="M18.4 10.6C16.55 8.99 14.15 8 11.5 8c-4.65 0-8.58 3.03-9.96 7.22L3.9 16c1.05-3.19 4.05-5.5 7.6-5.5 1.95 0 3.73.72 5.12 1.88L13 16h9V7l-3.6 3.6z"/></svg>
          </t-button>
        </t-tooltip>
      </div>
    </div>

    <!-- 隐藏的文件输入框，用于图片上传 -->
    <input
      ref="imageInputRef"
      type="file"
      accept="image/*"
      style="display: none"
      @change="handleImageFileChange"
    />

    <editor-content :editor="editor" class="editor-content" />
  </div>
</template>

<script setup>
import { watch, onBeforeUnmount, ref } from 'vue'
import { useEditor, EditorContent } from '@tiptap/vue-3'
import StarterKit from '@tiptap/starter-kit'
import Image from '@tiptap/extension-image'
import Link from '@tiptap/extension-link'
import TextAlign from '@tiptap/extension-text-align'
import Placeholder from '@tiptap/extension-placeholder'
import { MessagePlugin } from 'tdesign-vue-next'

const props = defineProps({
  modelValue: {
    type: String,
    default: ''
  },
  placeholder: {
    type: String,
    default: '请输入内容...'
  },
  minHeight: {
    type: String,
    default: '200px'
  }
})

const emit = defineEmits(['update:modelValue'])

// 图片上传相关的 ref
const imageInputRef = ref(null)

const editor = useEditor({
  content: props.modelValue,
  extensions: [
    StarterKit.configure({
      heading: {
        levels: [1, 2, 3]
      }
    }),
    Image.configure({
      inline: false,
      allowBase64: true
    }),
    Link.configure({
      openOnClick: false,
      HTMLAttributes: {
        target: '_blank',
        rel: 'noopener noreferrer'
      }
    }),
    TextAlign.configure({
      types: ['heading', 'paragraph']
    }),
    Placeholder.configure({
      placeholder: props.placeholder
    })
  ],
  onUpdate: ({ editor }) => {
    emit('update:modelValue', editor.getHTML())
  }
})

// 监听外部值变化
watch(() => props.modelValue, (value) => {
  if (editor.value && value !== editor.value.getHTML()) {
    editor.value.commands.setContent(value, false)
  }
})

// 触发图片上传
function triggerImageUpload() {
  if (imageInputRef.value) {
    imageInputRef.value.click()
  }
}

// 处理选择的图片文件（Base64 内嵌方式，无需上传到服务器）
function handleImageFileChange(event) {
  const file = event.target.files?.[0]
  if (!file) return

  // 验证文件类型
  if (!file.type.startsWith('image/')) {
    MessagePlugin.warning('请选择图片文件')
    return
  }

  // 验证文件大小（5MB）
  if (file.size > 5 * 1024 * 1024) {
    MessagePlugin.warning('图片大小不能超过 5MB')
    return
  }

  // 使用 FileReader 读取文件并转为 base64
  const reader = new FileReader()
  reader.onload = (e) => {
    // 直接插入 base64 图片到编辑器
    editor.value.chain().focus().setImage({ src: e.target.result }).run()
    MessagePlugin.success('图片插入成功')
  }
  reader.onerror = () => {
    MessagePlugin.error('图片读取失败')
  }
  reader.readAsDataURL(file)

  // 清空 input 以便重复选择同一文件
  if (imageInputRef.value) {
    imageInputRef.value.value = ''
  }
}

// 设置链接
function setLink() {
  const previousUrl = editor.value.getAttributes('link').href
  const url = window.prompt('请输入链接地址', previousUrl || 'https://')

  if (url === null) {
    return
  }

  if (url === '') {
    editor.value.chain().focus().extendMarkRange('link').unsetLink().run()
    return
  }

  editor.value.chain().focus().extendMarkRange('link').setLink({ href: url }).run()
}

onBeforeUnmount(() => {
  if (editor.value) {
    editor.value.destroy()
  }
})

// 暴露方法
defineExpose({
  editor
})
</script>

<style scoped lang="scss">
.rich-editor-wrapper {
  border: 1px solid var(--td-border-level-1-color, #e7e9ef);
  border-radius: 6px;
  overflow: hidden;
  background: #fff;
  transition: border-color 0.2s;

  &:focus-within {
    border-color: var(--td-brand-color, #0052d9);
  }
}

.editor-toolbar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 4px;
  padding: 8px 12px;
  border-bottom: 1px solid var(--td-border-level-1-color, #e7e9ef);
  background: #fafbfc;

  :deep(.t-button) {
    padding: 4px 6px;
    min-width: 28px;
    height: 28px;
    font-size: 12px;
    font-weight: 600;
    border-radius: 4px;
    color: #555;

    &.is-active {
      background: var(--td-brand-color-light, #ecf2ff);
      color: var(--td-brand-color, #0052d9);
    }

    &:hover:not(:disabled) {
      background: var(--td-gray-hover, #f2f2f2);
      color: #333;
    }

    &:disabled {
      opacity: 0.4;
    }

    svg {
      width: 16px;
      height: 16px;
    }
  }

  :deep(.t-divider) {
    margin: 0 2px;
    height: 20px;
  }
}

.editor-content {
  :deep(.tiptap) {
    padding: 16px;
    min-height: v-bind(minHeight);
    max-height: 400px;
    overflow-y: auto;
    outline: none;
    font-size: 14px;
    line-height: 1.7;
    color: var(--td-text-color-primary, #333);

    > * + * {
      margin-top: 0.75em;
    }

    h1, h2, h3 {
      font-weight: 600;
      line-height: 1.4;
    }

    h1 { font-size: 1.8em; }
    h2 { font-size: 1.5em; }
    h3 { font-size: 1.25em; }

    ul, ol {
      padding-left: 1.5em;

      li {
        margin: 0.25em 0;
      }
    }

    blockquote {
      border-left: 4px solid var(--td-brand-color, #0052d9);
      padding-left: 1em;
      margin-left: 0;
      color: var(--td-text-color-secondary, #666);
      font-style: italic;
    }

    code {
      background: #f5f5f5;
      border-radius: 3px;
      padding: 0.15em 0.4em;
      font-family: 'SF Mono', 'Fira Code', monospace;
      font-size: 0.9em;
      color: #d63384;
    }

    pre {
      background: #1e1e1e;
      color: #d4d4d4;
      border-radius: 6px;
      padding: 1em;
      overflow-x: auto;

      code {
        background: transparent;
        color: inherit;
        padding: 0;
        font-size: 0.9em;
      }
    }

    a {
      color: var(--td-brand-color, #0052d9);
      text-decoration: underline;
      cursor: pointer;

      &:hover {
        opacity: 0.8;
      }
    }

    img {
      max-width: 100%;
      height: auto;
      border-radius: 4px;
    }

    hr {
      border: none;
      border-top: 2px solid var(--td-border-level-1-color, #e7e9ef);
      margin: 1.5em 0;
    }

    p.is-editor-empty:first-child::before {
      content: attr(data-placeholder);
      float: left;
      color: var(--td-text-color-placeholder, #adb3bc);
      pointer-events: none;
      height: 0;
    }
  }
}
</style>
