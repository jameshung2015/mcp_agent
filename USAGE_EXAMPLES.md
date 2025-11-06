# GitHub Stars MCP 使用示例

本文档提供详细的使用示例，展示如何使用 GitHub Stars MCP 服务器的各种功能。

## 前置准备

1. 确保已安装并配置好 MCP 服务器
2. （可选）配置 GitHub Personal Access Token 以避免速率限制

## 示例 1: 获取 Star 项目列表

### 获取前 10 个项目

**请求：**
```json
{
  "tool": "get_starred_repos",
  "arguments": {
    "username": "torvalds",
    "limit": 10
  }
}
```

**响应示例：**
```json
{
  "username": "torvalds",
  "total_count": 10,
  "repositories": [
    {
      "full_name": "example/repo",
      "description": "An awesome project",
      "language": "Python",
      "stars": 1234,
      "forks": 567,
      "url": "https://github.com/example/repo",
      "topics": ["python", "api", "web"],
      "archived": false,
      "updated_at": "2024-01-15T10:30:00Z"
    }
  ]
}
```

### 获取所有项目

**请求：**
```json
{
  "tool": "get_starred_repos",
  "arguments": {
    "username": "octocat"
  }
}
```

## 示例 2: 分析 Star 项目统计

### 完整分析

**请求：**
```json
{
  "tool": "analyze_starred_repos",
  "arguments": {
    "username": "torvalds"
  }
}
```

**响应示例：**
```json
{
  "username": "torvalds",
  "analysis": {
    "total_count": 150,
    "statistics": {
      "total_stars": 1500000,
      "average_stars": 10000,
      "total_forks": 300000,
      "average_forks": 2000,
      "archived_count": 5,
      "has_wiki_count": 120,
      "has_issues_count": 145
    },
    "languages": {
      "total_unique": 15,
      "top_languages": [
        {"language": "C", "count": 45},
        {"language": "Python", "count": 30},
        {"language": "JavaScript", "count": 25},
        {"language": "Go", "count": 20},
        {"language": "Rust", "count": 15}
      ]
    },
    "topics": {
      "total_unique": 200,
      "top_topics": [
        {"topic": "linux", "count": 30},
        {"topic": "kernel", "count": 25},
        {"topic": "operating-system", "count": 20},
        {"topic": "systems-programming", "count": 15}
      ]
    },
    "most_starred": {
      "name": "torvalds/linux",
      "stars": 150000,
      "description": "Linux kernel source tree",
      "url": "https://github.com/torvalds/linux"
    },
    "most_forked": {
      "name": "torvalds/linux",
      "forks": 50000,
      "description": "Linux kernel source tree",
      "url": "https://github.com/torvalds/linux"
    }
  }
}
```

### 分析结果解读

分析结果包含以下关键信息：

1. **总体统计**：总项目数、总 star 数、平均值等
2. **编程语言分布**：了解用户关注的技术栈
3. **主题分析**：发现用户的兴趣领域
4. **热门项目**：最受欢迎的 starred 项目

## 示例 3: 搜索 Star 项目

### 搜索特定关键词

**请求：**
```json
{
  "tool": "search_starred_repos",
  "arguments": {
    "username": "octocat",
    "query": "machine learning"
  }
}
```

**响应示例：**
```json
{
  "username": "octocat",
  "query": "machine learning",
  "total_matches": 25,
  "repositories": [
    {
      "full_name": "tensorflow/tensorflow",
      "description": "An Open Source Machine Learning Framework",
      "language": "Python",
      "stars": 180000,
      "forks": 88000,
      "url": "https://github.com/tensorflow/tensorflow",
      "topics": ["machine-learning", "deep-learning", "tensorflow"],
      "archived": false
    }
  ]
}
```

### 搜索用例

- 搜索特定技术：`"rust"`, `"kubernetes"`, `"react"`
- 搜索领域：`"machine learning"`, `"web development"`, `"security"`
- 搜索特定项目类型：`"cli"`, `"library"`, `"framework"`

## 示例 4: 过滤 Star 项目

### 按编程语言过滤

**请求：**
```json
{
  "tool": "filter_starred_repos",
  "arguments": {
    "username": "octocat",
    "language": "Python"
  }
}
```

### 按多个条件过滤

**请求：**
```json
{
  "tool": "filter_starred_repos",
  "arguments": {
    "username": "octocat",
    "language": "Python",
    "min_stars": 1000,
    "archived": false
  }
}
```

**响应示例：**
```json
{
  "username": "octocat",
  "filters": [
    "language=Python",
    "min_stars=1000",
    "archived=false"
  ],
  "total_matches": 15,
  "repositories": [
    {
      "full_name": "django/django",
      "description": "The Web framework for perfectionists with deadlines",
      "language": "Python",
      "stars": 75000,
      "forks": 29000,
      "url": "https://github.com/django/django",
      "topics": ["django", "python", "web-framework"],
      "archived": false
    }
  ]
}
```

### 按主题过滤

**请求：**
```json
{
  "tool": "filter_starred_repos",
  "arguments": {
    "username": "octocat",
    "topic": "kubernetes"
  }
}
```

### 组合过滤示例

#### 1. 寻找热门的 Go 语言项目
```json
{
  "tool": "filter_starred_repos",
  "arguments": {
    "username": "octocat",
    "language": "Go",
    "min_stars": 5000
  }
}
```

#### 2. 寻找活跃的 Rust 项目（非归档）
```json
{
  "tool": "filter_starred_repos",
  "arguments": {
    "username": "octocat",
    "language": "Rust",
    "archived": false
  }
}
```

#### 3. 寻找云原生相关项目
```json
{
  "tool": "filter_starred_repos",
  "arguments": {
    "username": "octocat",
    "topic": "cloud-native",
    "min_stars": 1000
  }
}
```

## 实际应用场景

### 场景 1: 技术栈分析
了解某个开发者关注的技术栈和工具：

1. 使用 `analyze_starred_repos` 获取整体统计
2. 查看编程语言分布和热门主题
3. 使用 `filter_starred_repos` 深入特定语言的项目

### 场景 2: 学习资源发现
寻找学习某个技术的优质资源：

1. 找到该领域的知名开发者
2. 使用 `search_starred_repos` 搜索相关关键词
3. 使用 `filter_starred_repos` 筛选高星项目

### 场景 3: 项目调研
在开始新项目前，了解现有的类似项目：

1. 搜索特定关键词或主题
2. 过滤出高星且活跃的项目
3. 分析这些项目的特点和技术选型

### 场景 4: 技术趋势观察
观察某个领域的技术趋势：

1. 分析多个相关开发者的 starred 项目
2. 对比不同时期的主题分布
3. 识别新兴技术和工具

## 最佳实践

### 1. 合理使用分页和限制
对于 star 数量很多的用户，建议：
- 先使用 `limit` 参数获取少量数据测试
- 使用分析功能获取概览而不是列出所有项目

### 2. 组合使用不同工具
- 先用 `analyze_starred_repos` 了解整体情况
- 再用 `filter_starred_repos` 或 `search_starred_repos` 深入特定领域

### 3. 配置 GitHub Token
- 避免速率限制
- 获得更好的性能和可靠性

### 4. 利用过滤功能
- 使用 `min_stars` 过滤出质量较高的项目
- 使用 `archived: false` 只查看活跃项目
- 组合多个过滤条件精确定位目标项目

## 错误处理

### 用户不存在
```json
{
  "error": "Error fetching starred repositories: 404 Not Found"
}
```

**解决方案**：检查用户名拼写

### 速率限制
```json
{
  "error": "Error fetching starred repositories: 403 Forbidden - API rate limit exceeded"
}
```

**解决方案**：配置 GitHub Personal Access Token

### 网络错误
```json
{
  "error": "Error fetching starred repositories: Connection timeout"
}
```

**解决方案**：检查网络连接，稍后重试

## 性能提示

1. **大量 Star 的用户**：
   - 首次查询可能需要较长时间
   - 考虑使用 `limit` 参数限制结果数量

2. **API 速率限制**：
   - 未认证：60 次/小时
   - 已认证：5000 次/小时
   - 建议配置 GitHub Token

3. **缓存**：
   - 考虑在客户端缓存结果
   - 避免频繁查询相同用户

## 更多帮助

如有问题或建议，请：
- 查看 [README.md](README.md) 了解基础配置
- 访问 [GitHub Issues](https://github.com/your-repo/issues) 报告问题
- 查看 [GitHub API 文档](https://docs.github.com/en/rest) 了解 API 详情
