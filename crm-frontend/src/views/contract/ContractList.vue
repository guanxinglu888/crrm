<template>
  <div class="page-container">
    <div class="page-header">
      <h2>合同管理</h2>
    </div>

    <!-- 顶部统计面板 -->
    <div class="stats-panel">
      <el-row :gutter="16">
        <el-col :span="8">
          <el-card shadow="hover" class="stat-card">
            <div class="stat-content">
              <div class="stat-icon" style="background:linear-gradient(135deg,#667eea,#764ba2)">
                <el-icon :size="28"><Document /></el-icon>
              </div>
              <div class="stat-info">
                <div class="stat-value">{{ stats.totalCount }}</div>
                <div class="stat-label">合同总数</div>
              </div>
            </div>
          </el-card>
        </el-col>
        <el-col :span="8">
          <el-card shadow="hover" class="stat-card">
            <div class="stat-content">
              <div class="stat-icon" style="background:linear-gradient(135deg,#f093fb,#f5576c)">
                <el-icon :size="28"><Money /></el-icon>
              </div>
              <div class="stat-info">
                <div class="stat-value">¥{{ formatMoney(stats.totalAmount) }}</div>
                <div class="stat-label">合同总金额</div>
              </div>
            </div>
          </el-card>
        </el-col>
        <el-col :span="8">
          <el-card shadow="hover" class="stat-card">
            <div class="stat-content">
              <div class="stat-icon" style="background:linear-gradient(135deg,#4facfe,#00f2fe)">
                <el-icon :size="28"><TrendCharts /></el-icon>
              </div>
              <div class="stat-info">
                <div class="stat-value">{{ stats.paymentRate }}%</div>
                <div class="stat-label">回款率</div>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>
      <el-row :gutter="16" style="margin-top:16px">
        <el-col :span="8">
          <el-card shadow="hover" class="stat-card">
            <div class="stat-content">
              <div class="stat-icon" style="background:linear-gradient(135deg,#43e97b,#38f9d7)">
                <el-icon :size="28"><Calendar /></el-icon>
              </div>
              <div class="stat-info">
                <div class="stat-value">{{ stats.monthNewCount }}份 / ¥{{ formatMoney(stats.monthNewAmount) }}</div>
                <div class="stat-label">本月新签</div>
              </div>
            </div>
          </el-card>
        </el-col>
        <el-col :span="8">
          <el-card shadow="hover" class="stat-card">
            <div class="stat-content">
              <div class="stat-icon" style="background:linear-gradient(135deg,#fa709a,#fee140)">
                <el-icon :size="28"><Warning /></el-icon>
              </div>
              <div class="stat-info">
                <div class="stat-value">{{ stats.expiringSoon }}份</div>
                <div class="stat-label">即将到期(30天内)</div>
              </div>
            </div>
          </el-card>
        </el-col>
        <el-col :span="8">
          <el-card shadow="hover" class="stat-card">
            <div class="stat-content">
              <div class="stat-icon" style="background:linear-gradient(135deg,#a18cd1,#fbc2eb)">
                <el-icon :size="28"><Timer /></el-icon>
              </div>
              <div class="stat-info">
                <div class="stat-value">{{ stats.avgCycle }}天</div>
                <div class="stat-label">平均周期</div>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </div>

    <div class="search-bar">
      <el-input v-model="keyword" placeholder="搜索合同编号/名称" clearable style="width:200px" @keyup.enter="loadList" />
      <el-select v-model="filterStatus" placeholder="状态" clearable style="width:120px">
        <el-option label="草稿" :value="0" />
        <el-option label="执行中" :value="1" />
        <el-option label="已完成" :value="2" />
        <el-option label="已终止" :value="3" />
      </el-select>
      <el-button type="primary" @click="loadList">搜索</el-button>
      <el-button type="success" @click="openCreateDialog">新建合同</el-button>
      <el-button type="info" @click="showFieldConfigDialog"><el-icon><Setting /></el-icon>字段配置</el-button>
    </div>

    <!-- R12: 合同到期续费提醒 -->
    <div v-if="expiringContracts.length > 0" class="renewal-alert-banner">
      <div class="alert-icon">⏰</div>
      <div class="alert-content">
        <span class="alert-title">{{ expiringContracts.length }} 个合同即将到期，建议提前启动续费</span>
        <div class="alert-list">
          <span v-for="(c, idx) in expiringContracts.slice(0, 5)" :key="idx" class="alert-item" :class="'alert-' + getExpireDaysClass(c)">
            {{ c.customer_name || c.contract_name }} ({{ getExpireDays(c) }}天)
          </span>
          <span v-if="expiringContracts.length > 5" class="alert-more">+{{ expiringContracts.length - 5 }}个</span>
        </div>
      </div>
      <el-button type="success" size="small" @click="batchCreateRenewals">🔄 一键建续费</el-button>
    </div>

    <el-table :data="contractList" v-loading="loading" border stripe>
      <!-- 动态渲染所有字段列 -->
      <template v-for="field in visibleFieldConfigs" :key="field.field_key">
        <!-- 合同编号 -->
        <el-table-column
          v-if="field.field_key === 'contract_no'"
          :prop="field.field_key"
          :label="field.field_name"
          :width="field.field_width || 160"
          show-overflow-tooltip
        />
        <!-- 合同名称 -->
        <el-table-column
          v-else-if="field.field_key === 'contract_name'"
          :prop="field.field_key"
          :label="field.field_name"
          :width="field.field_width || 180"
          show-overflow-tooltip
        />
        <!-- 客户 -->
        <el-table-column
          v-else-if="field.field_key === 'customer_name'"
          :label="field.field_name"
          :width="field.field_width || 150"
        >
          <template #default="{row}">
            {{ getCustomerName(row.customer_id) }}
          </template>
        </el-table-column>
        <!-- 合同类型 -->
        <el-table-column
          v-else-if="field.field_key === 'contract_type'"
          :prop="field.field_key"
          :label="field.field_name"
          :width="field.field_width || 80"
        />
        <!-- 签约人 -->
        <el-table-column
          v-else-if="field.field_key === 'signer_name'"
          :prop="field.field_key"
          :label="field.field_name"
          :width="field.field_width || 90"
        />
        <!-- 合同金额 -->
        <el-table-column
          v-else-if="field.field_key === 'total_amount'"
          :label="field.field_name"
          :width="field.field_width || 120"
          align="right"
        >
          <template #default="{row}">¥{{ formatMoney(row.total_amount) }}</template>
        </el-table-column>
        <!-- 预估利润 -->
        <el-table-column
          v-else-if="field.field_key === 'profit'"
          :label="field.field_name"
          :width="field.field_width || 110"
          align="right"
        >
          <template #default="{row}">
            <span class="profit-text">¥{{ formatMoney(calculateContractProfit(row)) }}</span>
          </template>
        </el-table-column>
        <!-- 利润率 -->
        <el-table-column
          v-else-if="field.field_key === 'profit_rate'"
          :label="field.field_name"
          :width="field.field_width || 140"
        >
          <template #default="{row}">
            <div class="profit-rate-bar">
              <el-progress
                :percentage="Math.min(parseFloat(calculateContractProfitRate(row)), 100)"
                :stroke-width="14"
                :show-text="false"
                :color="getContractProfitColor(row)"
              />
              <span class="profit-rate-text">{{ calculateContractProfitRate(row) }}%</span>
            </div>
          </template>
        </el-table-column>
        <!-- 已付金额 -->
        <el-table-column
          v-else-if="field.field_key === 'paid_amount'"
          :label="field.field_name"
          :width="field.field_width || 120"
          align="right"
        >
          <template #default="{row}">¥{{ formatMoney(row.paid_amount) }}</template>
        </el-table-column>
        <!-- 回款进度 -->
        <el-table-column
          v-else-if="field.field_key === 'payment_progress'"
          :label="field.field_name"
          :width="field.field_width || 160"
        >
          <template #default="{row}">
            <div class="payment-progress-ring">
              <el-progress
                type="circle"
                :percentage="getPaymentPercent(row)"
                :width="44"
                :stroke-width="5"
                :color="getPaymentColor(row)"
              >
                <span class="ring-percent">{{ getPaymentPercent(row) }}%</span>
              </el-progress>
            </div>
          </template>
        </el-table-column>
        <!-- 状态 -->
        <el-table-column
          v-else-if="field.field_key === 'status'"
          :label="field.field_name"
          :width="field.field_width || 90"
        >
          <template #default="{row}">
            <el-tag :type="statusType(row.status)">{{ statusText(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <!-- 开始日期 -->
        <el-table-column
          v-else-if="field.field_key === 'start_date'"
          :prop="field.field_key"
          :label="field.field_name"
          :width="field.field_width || 110"
        />
        <!-- 结束日期 -->
        <el-table-column
          v-else-if="field.field_key === 'end_date'"
          :label="field.field_name"
          :width="field.field_width || 110"
        >
          <template #default="{row}">
            <span :class="{'expire-warning': isExpiringSoon(row.end_date), 'expire-danger': isExpired(row.end_date)}">{{ row.end_date }}</span>
          </template>
        </el-table-column>
        <!-- 剩余天数 -->
        <el-table-column
          v-else-if="field.field_key === 'remaining_days'"
          :label="field.field_name"
          :width="field.field_width || 90"
          align="center"
        >
          <template #default="{row}">
            <span :class="getRemainingClass(row.end_date)">{{ getRemainingDays(row.end_date) }}</span>
          </template>
        </el-table-column>
        <!-- 签约日期 -->
        <el-table-column
          v-else-if="field.field_key === 'sign_date'"
          :prop="field.field_key"
          :label="field.field_name"
          :width="field.field_width || 110"
        />
        <!-- 备注 -->
        <el-table-column
          v-else-if="field.field_key === 'remark'"
          :prop="field.field_key"
          :label="field.field_name"
          :width="field.field_width || 150"
          show-overflow-tooltip
        />
        <!-- 普通字段 - 默认渲染 -->
        <el-table-column
          v-else
          :prop="field.field_key"
          :label="field.field_name"
          :width="field.field_width || 120"
          show-overflow-tooltip
        />
      </template>
      <el-table-column label="操作" width="360" fixed="right">
        <template #default="{row}">
          <el-button type="primary" link size="small" @click="viewDetail(row)">详情</el-button>
          <el-button type="success" link size="small" @click="openPaymentDialog(row)">回款</el-button>
          <el-button type="warning" link size="small" @click="changeStatus(row)">状态</el-button>
          <el-button v-if="isExpiringSoon(row.end_date)" type="danger" link size="small" @click="openRenewDialog(row)">续签</el-button>
          <el-button type="info" link size="small" @click="handleEdit(row)">编辑</el-button>
          <el-button type="primary" link size="small" @click="handlePrint(row)">打印</el-button>
          <el-button type="danger" link size="small" @click="handleDelete(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-pagination v-model:current-page="page" v-model:page-size="size" :total="total" :page-sizes="[10,20,50,100]" layout="total, sizes, prev, pager, next" @current-change="loadList" @size-change="loadList" />

    <!-- 新建/编辑合同弹窗 - 使用统一组件 -->
    <ContractFormDialog
      v-if="formVisible"
      :visible="formVisible"
      :mode="editingId ? 'edit' : 'create'"
      :edit-id="editingId"
      :edit-data="editingContract"
      @update:visible="formVisible = $event"
      @success="handleSuccess"
    />

    <!-- 回款记录弹窗 -->
    <el-dialog v-model="paymentVisible" title="添加回款记录" width="500px" destroy-on-close>
      <el-form :model="paymentForm" label-width="100px">
        <el-form-item label="合同编号"><el-input :model-value="currentContract?.contract_no" disabled /></el-form-item>
        <el-form-item label="合同金额"><el-input :model-value="'¥'+formatMoney(currentContract?.total_amount)" disabled /></el-form-item>
        <el-form-item label="已付金额"><el-input :model-value="'¥'+formatMoney(currentContract?.paid_amount)" disabled /></el-form-item>
        <el-form-item label="回款金额"><el-input-number v-model="paymentForm.amount" :min="0.01" :precision="2" style="width:100%" /></el-form-item>
        <el-form-item label="回款日期"><el-date-picker v-model="paymentForm.payment_date" type="date" value-format="YYYY-MM-DD" style="width:100%" /></el-form-item>
        <el-form-item label="付款方式">
          <el-select v-model="paymentForm.payment_method" style="width:100%">
            <el-option label="银行转账" value="银行转账" /><el-option label="现金" value="现金" /><el-option label="支票" value="支票" /><el-option label="其他" value="其他" />
          </el-select>
        </el-form-item>
        <el-form-item label="流水号"><el-input v-model="paymentForm.payment_no" /></el-form-item>
        <el-form-item label="备注"><el-input v-model="paymentForm.remark" type="textarea" :rows="2" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="paymentVisible=false">取消</el-button>
        <el-button type="primary" @click="submitPayment">确定</el-button>
      </template>
    </el-dialog>

    <!-- 详情弹窗（含Tab页签） -->
    <el-dialog v-model="detailVisible" title="合同详情" width="900px" destroy-on-close>
      <template v-if="detailData">
        <el-tabs v-model="detailTab">
          <!-- 基本信息 Tab -->
          <el-tab-pane label="基本信息" name="basic">
            <el-descriptions :column="3" border>
              <el-descriptions-item label="合同编号">{{ detailData.contract_no }}</el-descriptions-item>
              <el-descriptions-item label="合同名称">{{ detailData.contract_name }}</el-descriptions-item>
              <el-descriptions-item label="客户">{{ getCustomerName(detailData.customer_id) }}</el-descriptions-item>
              <el-descriptions-item label="类型">{{ detailData.contract_type }}</el-descriptions-item>
              <el-descriptions-item label="签约人">{{ detailData.signer_name || '-' }}</el-descriptions-item>
              <el-descriptions-item label="合同金额">¥{{ formatMoney(detailData.total_amount) }}</el-descriptions-item>
              <el-descriptions-item label="已付金额">¥{{ formatMoney(detailData.paid_amount) }}</el-descriptions-item>
              <el-descriptions-item label="预估利润">¥{{ formatMoney(calculateDetailProfit(detailData)) }}</el-descriptions-item>
              <el-descriptions-item label="状态"><el-tag :type="statusType(detailData.status)">{{ statusText(detailData.status) }}</el-tag></el-descriptions-item>
              <el-descriptions-item label="开始日期">{{ detailData.start_date }}</el-descriptions-item>
              <el-descriptions-item label="结束日期">{{ detailData.end_date }}</el-descriptions-item>
              <el-descriptions-item label="剩余天数">{{ getRemainingDays(detailData.end_date) }}天</el-descriptions-item>
              <el-descriptions-item label="备注" :span="3">{{ detailData.remark || '-' }}</el-descriptions-item>
            </el-descriptions>

            <!-- 利润分析卡片 -->
            <el-card class="profit-analysis-card" shadow="never" style="margin-top:16px">
              <template #header><span>📊 利润分析</span></template>

              <!-- 有产品明细时显示精确核算 -->
              <template v-if="detailData.items && detailData.items.length > 0">
                <el-row :gutter="20">
                  <el-col :span="6">
                    <div class="profit-item">
                      <div class="profit-label">合同总额</div>
                      <div class="profit-val">¥{{ formatMoney(detailData.total_amount) }}</div>
                    </div>
                  </el-col>
                  <el-col :span="6">
                    <div class="profit-item">
                      <div class="profit-label">产品成本</div>
                      <div class="profit-val cost-color">¥{{ formatMoney(calculateDetailTotalCost(detailData)) }}</div>
                    </div>
                  </el-col>
                  <el-col :span="6">
                    <div class="profit-item">
                      <div class="profit-label">预计利润</div>
                      <div class="profit-val" :class="calculateDetailProfit(detailData) >= 0 ? 'profit-color' : 'loss-color'">
                        ¥{{ formatMoney(Math.abs(calculateDetailProfit(detailData))) }}
                      </div>
                    </div>
                  </el-col>
                  <el-col :span="6">
                    <div class="profit-item">
                      <div class="profit-label">利润率</div>
                      <div class="profit-val">
                        <el-tag :type="getDetailRateTagType(detailData)" effect="dark" size="large">
                          {{ calculateDetailProfitRate(detailData) }}%
                        </el-tag>
                      </div>
                    </div>
                  </el-col>
                </el-row>
                <div style="margin-top:12px">
                  <el-progress
                    :percentage="Math.min(parseFloat(calculateDetailProfitRate(detailData)), 100)"
                    :stroke-width="18"
                    :format="(p)=>'利润率 ' + p + '%'"
                    :color="getDetailProgressColor(detailData)"
                  />
                </div>

                <!-- R11: 产品明细成本明细表 -->
                <h4 style="margin:16px 0 8px">产品成本明细</h4>
                <el-table :data="detailData.items || []" border size="small" :show-header="true">
                  <el-table-column prop="product_name" label="产品" min-width="150" />
                  <el-table-column prop="quantity" label="数量" width="70" align="center" />
                  <el-table-column label="单价" width="100" align="right">
                    <template #default="{row}">¥{{ formatMoney(row.unit_price || 0) }}</template>
                  </el-table-column>
                  <el-table-column label="成本单价" width="100" align="right">
                    <template #default="{row}">¥{{ formatMoney(row.cost_price || 0) }}</template>
                  </el-table-column>
                  <el-table-column label="销售小计" width="100" align="right">
                    <template #default="{row}">¥{{ formatMoney((row.quantity||0)*(row.unit_price||0)) }}</template>
                  </el-table-column>
                  <el-table-column label="成本小计" width="100" align="right">
                    <template #default="{row}">¥{{ formatMoney((row.quantity||0)*(row.cost_price||0)) }}</template>
                  </el-table-column>
                  <el-table-column label="行利润" width="100" align="right">
                    <template #default="{row}">
                      <span :style="{ color: (row.quantity||0)*(row.unit_price||0) - (row.quantity||0)*(row.cost_price||0) >= 0 ? '#10b981' : '#ef4444', fontWeight: 600 }">
                        ¥{{ formatMoney((row.quantity||0)*(row.unit_price||0) - (row.quantity||0)*(row.cost_price||0)) }}
                      </span>
                    </template>
                  </el-table-column>
                </el-table>
              </template>

              <!-- 无产品明细时的提示 -->
              <el-result v-else icon="warning" title="缺少产品明细" sub-title="该合同未关联产品明细，无法自动核算成本。请从报价单转入或手动补充产品信息。">
                <template #extra>
                  <el-button type="primary" size="small">关联报价单</el-button>
                </template>
              </el-result>
            </el-card>
          </el-tab-pane>

          <!-- 回款记录 Tab -->
          <el-tab-pane label="回款记录" name="payments">
            <h4 style="margin:0 0 12px">回款记录明细</h4>
            <el-table :data="detailData.payments || []" border size="small">
              <el-table-column prop="payment_date" label="回款日期" width="110" />
              <el-table-column label="金额" width="120" align="right">
                <template #default="{row}">¥{{ formatMoney(row.amount) }}</template>
              </el-table-column>
              <el-table-column prop="payment_method" label="付款方式" width="100" />
              <el-table-column prop="payment_no" label="流水号" width="150" />
              <el-table-column prop="remark" label="备注" />
              <el-table-column label="操作" width="70">
                <template #default="{row}">
                  <el-button type="danger" link size="small" @click="deletePayment(row)">删除</el-button>
                </template>
              </el-table-column>
            </el-table>
            <div v-if="!detailData.payments?.length" style="text-align:center;color:#999;padding:20px">暂无回款记录</div>
          </el-tab-pane>

          <!-- 回款计划 Tab -->
          <el-tab-pane label="回款计划" name="plan">
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px">
              <h4 style="margin:0">分期付款计划</h4>
              <el-button type="primary" size="small" @click="addPaymentPlan">+ 添加期数</el-button>
            </div>
            <el-table :data="paymentPlanList" border size="small" :row-class-name="planRowClassName">
              <el-table-column prop="installment_no" label="期数" width="70" align="center" />
              <el-table-column prop="due_date" label="应还日期" width="120" />
              <el-table-column label="应还金额" width="120" align="right">
                <template #default="{row}">¥{{ formatMoney(row.due_amount) }}</template>
              </el-table-column>
              <el-table-column label="实还金额" width="120" align="right">
                <template #default="{row}">¥{{ formatMoney(row.paid_amount || 0) }}</template>
              </el-table-column>
              <el-table-column label="状态" width="90" align="center">
                <template #default="{row}">
                  <el-tag :type="getPlanStatusType(row)" size="small">{{ getPlanStatusText(row) }}</el-tag>
                </template>
              </el-table-column>
              <el-table-column label="操作" width="120">
                <template #default="{row}">
                  <el-button v-if="row.status !== 'paid'" type="success" link size="small" @click="quickPayPlan(row)">登记回款</el-button>
                  <span v-else style="color:#999;font-size:12px">已完成</span>
                </template>
              </el-table-column>
            </el-table>
            <div v-if="!paymentPlanList.length" style="text-align:center;color:#999;padding:20px">暂无回款计划</div>
          </el-tab-pane>

          <!-- 附件管理 Tab -->
          <el-tab-pane label="附件" name="attachments">
            <div style="margin-bottom:16px">
              <el-upload
                action="/upload"
                :headers="uploadHeaders"
                :data="{contract_id: detailData?.id}"
                :on-success="onUploadSuccess"
                :on-error="onUploadError"
                :file-list="attachmentList"
                multiple
                :limit="10"
              >
                <el-button type="primary" size="small">上传附件</el-button>
                <template #tip>
                  <div class="el-upload__tip">支持上传合同扫描件、补充协议等文件，单个文件不超过10MB</div>
                </template>
              </el-upload>
            </div>
            <el-table :data="attachmentList" border size="small" v-if="attachmentList.length">
              <el-table-column prop="name" label="文件名" min-width="200" show-overflow-tooltip />
              <el-table-column label="大小" width="90" align="center">
                <template #default="{row}">{{ formatFileSize(row.size) }}</template>
              </el-table-column>
              <el-table-column prop="upload_time" label="上传时间" width="170" />
              <el-table-column label="操作" width="140" align="center">
                <template #default="{row}">
                  <el-button type="primary" link size="small" @click="downloadAttachment(row)">下载</el-button>
                  <el-button type="danger" link size="small" @click="deleteAttachment(row)">删除</el-button>
                </template>
              </el-table-column>
            </el-table>
            <div v-if="!attachmentList.length" style="text-align:center;color:#999;padding:20px">暂无附件</div>
          </el-tab-pane>
        </el-tabs>
      </template>
    </el-dialog>

    <!-- 状态变更弹窗 -->
    <el-dialog v-model="statusVisible" title="变更合同状态" width="400px">
      <el-form label-width="80px">
        <el-form-item label="当前状态"><el-tag :type="statusType(currentContract?.status)">{{ statusText(currentContract?.status) }}</el-tag></el-form-item>
        <el-form-item label="新状态">
          <el-select v-model="newStatus" style="width:100%">
            <el-option label="草稿" :value="0" /><el-option label="执行中" :value="1" /><el-option label="已完成" :value="2" /><el-option label="已终止" :value="3" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="statusVisible=false">取消</el-button>
        <el-button type="primary" @click="submitStatus">确定</el-button>
      </template>
    </el-dialog>

    <!-- 续签弹窗 -->
    <el-dialog v-model="renewVisible" title="合同续签" width="600px" destroy-on-close>
      <el-alert type="info" :closable="false" style="margin-bottom:16px">
        当前合同：{{ renewContract?.contract_name }}，原到期日：{{ renewContract?.end_date }}
      </el-alert>
      <el-form :model="renewForm" label-width="120px">
        <el-form-item label="新合同期限" required>
          <el-date-picker v-model="renewForm.new_end_date" type="date" placeholder="选择新结束日期" value-format="YYYY-MM-DD" style="width:100%" />
        </el-form-item>
        <el-form-item label="续签时长">
          <el-select v-model="renewForm.renew_duration" placeholder="选择续签时长" style="width:100%">
            <el-option label="延长3个月" value="3m" />
            <el-option label="延长6个月" value="6m" />
            <el-option label="延长1年" value="1y" />
            <el-option label="延长2年" value="2y" />
            <el-option label="延长3年" value="3y" />
          </el-select>
        </el-form-item>
        <el-form-item label="条款调整说明">
          <el-input v-model="renewForm.clause_adjustment" type="textarea" :rows="4" placeholder="请输入条款变更或补充说明..." />
        </el-form-item>
        <el-form-item label="是否调整金额">
          <el-switch v-model="renewForm.adjust_amount" active-text="是" inactive-text="否" />
        </el-form-item>
        <el-form-item v-if="renewForm.adjust_amount" label="新合同金额">
          <el-input-number v-model="renewForm.new_total_amount" :min="0" :precision="2" style="width:100%" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="renewVisible=false">取消</el-button>
        <el-button type="primary" @click="submitRenew">确认续签</el-button>
      </template>
    </el-dialog>

    <!-- 字段配置对话框 -->
    <el-dialog v-model="fieldConfigVisible" title="合同列表字段显示配置" width="800px" destroy-on-close>
      <div class="field-config-desc">
        <el-alert type="info" :closable="false" show-icon>
          <template #title>
            勾选需要显示的字段，拖动可调整显示顺序
          </template>
        </el-alert>
      </div>

      <el-table
        :data="fieldConfigList"
        v-loading="fieldConfigLoading"
        row-key="id"
        border
        stripe
        style="margin-top: 16px"
        @row-click="handleFieldConfigRowClick"
      >
        <el-table-column type="index" width="50" label="序号" />
        <el-table-column prop="field_name" label="字段名称" width="150" />
        <el-table-column prop="field_key" label="字段标识" width="150">
          <template #default="{ row }">
            <el-tag size="small" type="info">{{ row.field_key }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="field_type" label="类型" width="80">
          <template #default="{ row }">
            <el-tag size="small" :type="getFieldTypeTag(row.field_type)">
              {{ getFieldTypeLabel(row.field_type) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="is_visible" label="显示" width="80" align="center">
          <template #default="{ row }">
            <el-switch v-model="row.is_visible" @change="(val) => handleFieldConfigVisibleChange(row, val)" />
          </template>
        </el-table-column>
        <el-table-column prop="field_width" label="列宽" width="180" align="center">
          <template #default="{ row }">
            <div style="display: flex; align-items: center; justify-content: center;">
              <el-input
                v-model="row.field_width"
                size="small"
                style="width: 110px;"
                @blur="handleFieldConfigWidthChange(row)"
                @keyup.enter="handleFieldConfigWidthChange(row)"
              >
                <template #append>px</template>
              </el-input>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="field_order" label="顺序" width="80" align="center">
          <template #default="{ row }">
            <span>{{ row.field_order }}</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="120" align="center" fixed="right">
          <template #default="{ $index }">
            <el-button-group>
              <el-button size="small" @click.stop="moveFieldConfigUp($index)" :disabled="$index === 0">
                <el-icon><ArrowUp /></el-icon>
              </el-button>
              <el-button size="small" @click.stop="moveFieldConfigDown($index)" :disabled="$index === fieldConfigList.length - 1">
                <el-icon><ArrowDown /></el-icon>
              </el-button>
            </el-button-group>
          </template>
        </el-table-column>
      </el-table>

      <template #footer>
        <div class="dialog-footer">
          <el-button @click="fieldConfigVisible = false">关闭</el-button>
          <el-button type="primary" @click="handleFieldConfigExport">
            <el-icon><Download /></el-icon>导出配置
          </el-button>
          <el-button type="danger" @click="handleFieldConfigReset" :disabled="fieldConfigLoading">
            <el-icon><RefreshLeft /></el-icon>恢复默认
          </el-button>
        </div>
      </template>
    </el-dialog>

    <PrintPreview v-model="printVisible" type="contract" :id="printingId" />
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { Document, Money, TrendCharts, Calendar, Warning, Timer, Setting, Download, RefreshLeft, ArrowUp, ArrowDown, Upload } from '@element-plus/icons-vue'
import request from '@/api/request'
import { getFieldConfigList, updateFieldConfig, batchUpdateFieldOrder, resetFieldConfig } from '@/api/fieldConfig'
import { ElMessage, ElMessageBox } from 'element-plus'
import { CONTRACT_STATUS_MAP } from '@/constants'
import PrintPreview from '@/components/print/PrintPreview.vue'
import ContractFormDialog from '@/components/contract/ContractFormDialog.vue'
import { getContractList, getContractStats, getContractDetail, deleteContract, updateContractStatus, createContractPayment, deleteContractPayment } from '@/api/contract'

const loading = ref(false)
const printVisible = ref(false)
const printingId = ref(null)
const contractList = ref([])
const total = ref(0)
const page = ref(1)
const size = ref(20)
const keyword = ref('')
const filterStatus = ref(null)
const customerOptions = ref([])

const formVisible = ref(false)
const editingId = ref(null)
const editingContract = ref(null)

const handleSuccess = () => {
  formVisible.value = false
  editingId.value = null
  editingContract.value = null
  loadList()
}

const openCreateDialog = () => {
  editingId.value = null
  editingContract.value = null
  formVisible.value = true
}

const handleEdit = async (row) => {
  try {
    const res = await getContractDetail(row.id)
    editingId.value = row.id
    editingContract.value = res.data?.data || res.data
    formVisible.value = true
  } catch (error) {
    ElMessage.error('获取合同详情失败，请稍后重试')
  }
}

const paymentVisible = ref(false)
const currentContract = ref(null)
const paymentForm = ref({})

const detailVisible = ref(false)
const detailData = ref(null)
const detailTab = ref('basic')

const statusVisible = ref(false)
const newStatus = ref(0)

const renewVisible = ref(false)
const renewContract = ref(null)
const renewForm = ref({
  new_end_date: '',
  renew_duration: '1y',
  clause_adjustment: '',
  adjust_amount: false,
  new_total_amount: 0
})

const paymentPlanList = ref([])
const attachmentList = ref([])

const uploadHeaders = computed(() => ({
  Authorization: 'Bearer ' + (localStorage.getItem('token') || '')
}))

const stats = reactive({
  totalCount: 0,
  totalAmount: 0,
  paymentRate: 0,
  monthNewCount: 0,
  monthNewAmount: 0,
  expiringSoon: 0,
  avgCycle: 0
})

// ============ 字段配置相关 ============
const fieldConfigVisible = ref(false)
const fieldConfigLoading = ref(false)
const fieldConfigList = ref([])

// 可见字段配置（按顺序排序）
const visibleFieldConfigs = computed(() => {
  return fieldConfigList.value
    .filter(f => f.is_visible)
    .sort((a, b) => (a.field_order || 0) - (b.field_order || 0))
})

// R12: 即将到期的合同列表（用于续费提醒）
const expiringContracts = computed(() => {
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  return contractList.value.filter(c => {
    if (!c.end_date || c.status === '已完成') return false
    const end = new Date(c.end_date)
    const diff = Math.ceil((end - today) / (1000 * 60 * 60 * 24))
    return diff >= 0 && diff <= 90
  }).sort((a, b) => new Date(a.end_date) - new Date(b.end_date))
})

const statusText = (s) => CONTRACT_STATUS_MAP[s]?.label || '未知'
const statusType = (s) => CONTRACT_STATUS_MAP[s]?.type || 'info'

const formatMoney = (v) => v != null ? Number(v).toLocaleString('zh-CN', {minimumFractionDigits:2, maximumFractionDigits:2}) : '0.00'

const formatFileSize = (bytes) => {
  if (!bytes || bytes === 0) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
}

// R11: 合同成本自动核算函数
const calculateContractProfit = (row) => {
  const items = row.items || []
  if (items.length > 0) {
    let totalCost = 0
    items.forEach(item => { totalCost += (item.quantity || 0) * (item.cost_price || 0) })
    return (row.total_amount || 0) - totalCost
  }
  // 无产品明细时返回0，提示需要录入
  return 0
}

const calculateContractProfitRate = (row) => {
  const items = row.items || []
  if (items.length > 0) {
    let totalCost = 0
    items.forEach(item => { totalCost += (item.quantity || 0) * (item.cost_price || 0) })
    const profit = (row.total_amount || 0) - totalCost
    return (row.total_amount || 0) > 0 ? (profit / (row.total_amount || 0) * 100).toFixed(1) : '0.0'
  }
  return '-'
}

const getContractProfitColor = (row) => {
  const rate = parseFloat(calculateContractProfitRate(row))
  if (rate >= 30) return '#67c23a'
  if (rate >= 15) return '#e6a23c'
  if (rate > 0) return '#f56c6c'
  return '#909399'
}

// 详情页专用核算
const calculateDetailTotalCost = (data) => {
  if (!data.items) return 0
  return data.items.reduce((sum, item) => sum + (item.quantity || 0) * (item.cost_price || 0), 0)
}

const calculateDetailProfit = (data) => {
  return (data.total_amount || 0) - calculateDetailTotalCost(data)
}

const calculateDetailProfitRate = (data) => {
  const cost = calculateDetailTotalCost(data)
  const profit = (data.total_amount || 0) - cost
  return (data.total_amount || 0) > 0 ? (profit / (data.total_amount || 0) * 100).toFixed(1) : '0.0'
}

const getDetailRateTagType = (data) => {
  const rate = parseFloat(calculateDetailProfitRate(data))
  if (rate >= 30) return 'success'
  if (rate >= 15) return 'warning'
  if (rate > 0) return 'danger'
  return 'info'
}

const getDetailProgressColor = (data) => {
  const rate = parseFloat(calculateDetailProfitRate(data))
  if (rate >= 30) return '#67c23a'
  if (rate >= 15) return '#e6a23c'
  if (rate > 0) return '#f56c6c'
  return '#909399'
}

const getPaymentPercent = (row) => {
  if (!row.total_amount || row.total_amount === 0) return 0
  return Math.min(Math.round((row.paid_amount || 0) / row.total_amount * 100), 100)
}

const getPaymentColor = (row) => {
  const pct = getPaymentPercent(row)
  if (pct >= 100) return '#67c23a'
  if (pct >= 50) return '#e6a23c'
  return '#f56c6c'
}

const getCustomerName = (id) => {
  const c = customerOptions.value.find(x => x.id === id)
  return c ? c.company_name : (id || '-')
}

const getRemainingDays = (endDate) => {
  if (!endDate) return '-'
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  const end = new Date(endDate)
  const diff = Math.ceil((end - today) / (1000 * 60 * 60 * 24))
  if (diff > 0) return diff + '天'
  if (diff === 0) return '今天'
  return Math.abs(diff) + '天(已过期)'
}

const getRemainingClass = (endDate) => {
  if (!endDate) return ''
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  const end = new Date(endDate)
  const diff = Math.ceil((end - today) / (1000 * 60 * 60 * 24))
  if (diff < 0) return 'days-expired'
  if (diff <= 7) return 'days-danger'
  if (diff <= 15) return 'days-warning'
  if (diff <= 30) return 'days-caution'
  return ''
}

const isExpiringSoon = (endDate) => {
  if (!endDate) return false
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  const end = new Date(endDate)
  const diff = Math.ceil((end - today) / (1000 * 60 * 60 * 24))
  return diff > 0 && diff <= 30
}

const isExpired = (endDate) => {
  if (!endDate) return false
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  const end = new Date(endDate)
  return end < today
}

const planRowClassName = ({row}) => {
  if (row.status !== 'paid' && row.due_date) {
    const today = new Date()
    today.setHours(0, 0, 0, 0)
    const due = new Date(row.due_date)
    if (due < today) return 'overdue-row'
  }
  return ''
}

const getPlanStatusType = (row) => {
  if (row.status === 'paid') return 'success'
  if (row.due_date && new Date(row.due_date) < new Date()) return 'danger'
  return 'warning'
}

const getPlanStatusText = (row) => {
  if (row.status === 'paid') return '已还清'
  if (row.due_date && new Date(row.due_date) < new Date()) return '已逾期'
  return '待还'
}

const loadStats = async () => {
  try {
    const res = await getContractStats()
    const d = res.data || {}
    stats.totalCount = d.total_count || 0
    stats.totalAmount = d.total_amount || 0
    stats.paymentRate = d.payment_rate || 0
    stats.monthNewCount = d.month_new_count || 0
    stats.monthNewAmount = d.month_new_amount || 0
    stats.expiringSoon = d.expiring_soon || 0
    stats.avgCycle = d.avg_cycle || 0
  } catch(e) {
    calcStatsFromList()
  }
}

const calcStatsFromList = () => {
  const list = contractList.value
  stats.totalCount = list.length
  let totalAmt = 0, paidAmt = 0, monthCnt = 0, monthAmt = 0, expireCnt = 0, totalDays = 0
  const now = new Date()
  const thisMonth = now.getMonth()
  const thisYear = now.getFullYear()
  const todayStr = now.toISOString().slice(0, 10)

  list.forEach(item => {
    totalAmt += Number(item.total_amount || 0)
    paidAmt += Number(item.paid_amount || 0)
    if (item.sign_date) {
      const sd = new Date(item.sign_date)
      if (sd.getMonth() === thisMonth && sd.getFullYear() === thisYear) {
        monthCnt++
        monthAmt += Number(item.total_amount || 0)
      }
    }
    if (item.end_date) {
      const ed = new Date(item.end_date)
      const diff = Math.ceil((ed - now) / (1000 * 60 * 60 * 24))
      if (diff > 0 && diff <= 30) expireCnt++
      if (item.start_date) {
        const st = new Date(item.start_date)
        totalDays += Math.ceil((ed - st) / (1000 * 60 * 60 * 24))
      }
    }
  })

  stats.totalAmount = totalAmt
  stats.paymentRate = totalAmt > 0 ? Math.round(paidAmt / totalAmt * 100) : 0
  stats.monthNewCount = monthCnt
  stats.monthNewAmount = monthAmt
  stats.expiringSoon = expireCnt
  stats.avgCycle = list.length > 0 ? Math.round(totalDays / list.length) : 0
}

const loadCustomers = async () => {
  try {
    const res = await getCustomerList({page:1, size:500, status:1})
    customerOptions.value = res.data?.items || []
  } catch(e) { console.error(e) }
}

const loadList = async () => {
  loading.value = true
  try {
    const params = {page: page.value, size: size.value}
    if (keyword.value) params.keyword = keyword.value
    if (filterStatus.value !== null && filterStatus.value !== '') params.status = filterStatus.value
    const res = await getContractList(params)
    contractList.value = res.data?.items || []
    total.value = res.data?.total || 0
    loadStats()
  } catch(e) { ElMessage.error('合同列表加载失败，请刷新页面重试') }
  finally { loading.value = false }
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm('确定删除合同"' + row.contract_name + '"?', '提示', {type:'warning'})
    await deleteContract(row.id)
    ElMessage.success('删除成功')
    loadList()
  } catch(e) { if (e !== 'cancel') ElMessage.error(e.response?.data?.detail || '合同删除失败，请稍后重试') }
}

const viewDetail = async (row) => {
  try {
    const res = await getContractDetail(row.id)
    detailData.value = res.data
    detailTab.value = 'basic'
    paymentPlanList.value = res.data?.payment_plan || []
    attachmentList.value = res.data?.attachments || []
    detailVisible.value = true
  } catch(e) { ElMessage.error('合同详情加载失败，请稍后重试') }
}

const openPaymentDialog = (row) => {
  currentContract.value = row
  paymentForm.value = {amount:0, payment_date:new Date().toISOString().slice(0,10), payment_method:'银行转账', payment_no:'', remark:''}
  paymentVisible.value = true
}

const submitPayment = async () => {
  try {
    await createContractPayment(currentContract.value.id, paymentForm.value)
    ElMessage.success('回款记录创建成功')
    paymentVisible.value = false
    loadList()
  } catch(e) { ElMessage.error(e.response?.data?.detail || '回款记录创建失败，请检查数据后重试') }
}

const deletePayment = async (row) => {
  try {
    await ElMessageBox.confirm('确定删除该回款记录?', '提示', {type:'warning'})
    await deleteContractPayment(row.id)
    ElMessage.success('删除成功')
    if (detailVisible.value && detailData.value) {
      const res = await getContractDetail(detailData.value.id)
      detailData.value = res.data
    }
    loadList()
  } catch(e) { if (e !== 'cancel') ElMessage.error('回款记录删除失败，请稍后重试') }
}

const changeStatus = (row) => {
  currentContract.value = row
  newStatus.value = row.status
  statusVisible.value = true
}

const handlePrint = (row) => {
  printingId.value = row.id
  printVisible.value = true
}

const submitStatus = async () => {
  try {
    await updateContractStatus(currentContract.value.id, {status: newStatus.value})
    ElMessage.success('状态更新成功')
    statusVisible.value = false
    loadList()
  } catch(e) { ElMessage.error(e.response?.data?.detail || '合同状态更新失败，请稍后重试') }
}

const openRenewDialog = (row) => {
  renewContract.value = row
  renewForm.value = {
    new_end_date: '',
    renew_duration: '1y',
    clause_adjustment: '基于原合同 ' + row.contract_name + ' 进行续签，延续原有合作条款。',
    adjust_amount: false,
    new_total_amount: row.total_amount || 0
  }
  renewVisible.value = true
}

const submitRenew = async () => {
  try {
    if (!renewForm.value.new_end_date && !renewForm.value.renew_duration) {
      ElMessage.warning('请选择新合同期限或续签时长')
      return
    }
    const payload = {
      contract_id: renewContract.value?.id,
      ...renewForm.value
    }
    await request.post('/contract/renew', payload)
    ElMessage.success('续签申请已提交')
    renewVisible.value = false
    loadList()
  } catch(e) { ElMessage.error(e.response?.data?.detail || '合同续签失败，请检查续签信息后重试') }
}

const addPaymentPlan = () => {
  const nextNo = (paymentPlanList.value.length || 0) + 1
  paymentPlanList.value.push({
    installment_no: nextNo,
    due_date: '',
    due_amount: 0,
    paid_amount: 0,
    status: 'pending'
  })
}

const quickPayPlan = async (row) => {
  if (!detailData.value) return
  currentContract.value = detailData.value
  paymentForm.value = {
    amount: (row.due_amount || 0) - (row.paid_amount || 0),
    payment_date: new Date().toISOString().slice(0, 10),
    payment_method: '银行转账',
    payment_no: '',
    remark: '第' + row.installment_no + '期回款登记',
    plan_id: row.id
  }
  paymentVisible.value = true
}

const onUploadSuccess = (response, file) => {
  ElMessage.success(file.name + ' 上传成功')
  if (response?.data) {
    attachmentList.value.push(response.data)
  }
}

const onUploadError = (err) => {
  ElMessage.error('合同附件上传失败，请检查文件大小和格式后重试')
}

const downloadAttachment = async (row) => {
  try {
    const res = await request.get('/contract/attachment/' + row.id + '/download', {responseType: 'blob'})
    const url = window.URL.createObjectURL(new Blob([res.data]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', row.name || '附件')
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    window.URL.revokeObjectURL(url)
  } catch(e) { ElMessage.error('附件下载失败，请稍后重试') }
}

const deleteAttachment = async (row) => {
  try {
    await ElMessageBox.confirm('确定删除附件 "' + row.name + '"?', '提示', {type:'warning'})
    await request.delete('/contract/attachment/' + row.id)
    ElMessage.success('删除成功')
    attachmentList.value = attachmentList.value.filter(a => a.id !== row.id)
  } catch(e) { if (e !== 'cancel') ElMessage.error('附件删除失败，请稍后重试') }
}

// R12: 续费提醒辅助函数
function getExpireDays(row) {
  if (!row.end_date) return '-'
  const today = new Date(); today.setHours(0, 0, 0, 0)
  const end = new Date(row.end_date)
  return Math.ceil((end - today) / (1000 * 60 * 60 * 24))
}

function getExpireDaysClass(row) {
  const d = getExpireDays(row)
  if (d <= 15) return 'critical'
  if (d <= 30) return 'warning'
  if (d <= 60) return 'caution'
  return 'normal'
}

async function batchCreateRenewals() {
  try {
    await ElMessageBox.confirm('确定为 ' + expiringContracts.value.length + ' 个即将到期的合同创建续费待办吗？', '批量创建续费', { type: 'info' })
    let successCount = 0
    for (const c of expiringContracts.value) {
      try {
        await createRenewal({
          customer_id: c.customer_id,
          contract_id: c.id,
          contract_amount: c.total_amount || c.amount || 0,
          renewal_amount: c.total_amount || c.amount || 0,
          renewal_start_date: c.end_date,
          renewal_end_date: addMonths(c.end_date, 12),
          discount_type: 'none',
          auto_renewal: 0,
          remark: '【系统自动】从合同 ' + (c.contract_no || c.id) + ' 到期自动创建',
          status: 0,
          _source_type: 'contract_expire',
          _source_id: c.id
        })
        successCount++
      } catch (e) { /* 续费创建失败 */ }
    }
    ElMessage.success('成功创建 ' + successCount + '/' + expiringContracts.value.length + ' 条续费待办')
  } catch (e) { if (e !== 'cancel') { /* 取消 */ } }
}

function addMonths(dateStr, months) {
  const d = new Date(dateStr)
  d.setMonth(d.getMonth() + months)
  return d.toISOString().slice(0, 10)
}

// ============ 字段配置方法 ============

// 获取字段类型标签
function getFieldTypeTag(type: string) {
  const tagMap: Record<string, string> = {
    'string': '',
    'text': 'info',
    'number': 'success',
    'select': 'warning',
    'date': 'danger',
    'boolean': 'info'
  }
  return tagMap[type] || ''
}

// 获取字段类型标签文字
function getFieldTypeLabel(type: string) {
  const labelMap: Record<string, string> = {
    'string': '文本',
    'text': '长文本',
    'number': '数字',
    'select': '下拉选择',
    'date': '日期',
    'boolean': '布尔值'
  }
  return labelMap[type] || type
}

// 当前模块类型
const MODULE_TYPE = 'contract'

// 获取字段列表
async function fetchFieldConfigList() {
  fieldConfigLoading.value = true
  try {
    const res = await getFieldConfigList(MODULE_TYPE)
    if (res.code === 200) {
      fieldConfigList.value = res.data.list.map((item: any) => ({
        ...item,
        editing: false,
        originalData: { ...item }
      }))
    } else {
      ElMessage.error(res.message || '获取字段列表失败')
    }
  } catch (error: any) {
    if (error.name === 'CanceledError' || error.message === 'canceled') {
      return
    }
    /* 获取字段列表失败 */
    ElMessage.error('获取字段列表失败')
  } finally {
    fieldConfigLoading.value = false
  }
}

// 显示字段配置对话框
function showFieldConfigDialog() {
  fieldConfigVisible.value = true
  fetchFieldConfigList()
}

// 可见性切换
async function handleFieldConfigVisibleChange(row: any, val: boolean) {
  try {
    const res = await updateFieldConfig(row.id, {
      is_visible: val
    })
    if (res.code !== 200) {
      row.is_visible = !val
      ElMessage.error(res.message || '字段配置更新失败，请稍后重试')
    } else {
      await fetchFieldConfigList()
    }
  } catch (error) {
    row.is_visible = !val
    ElMessage.error('字段配置保存失败，请稍后重试')
  }
}

// 上移字段
async function moveFieldConfigUp(index: number) {
  if (index === 0) return
  const list = fieldConfigList.value
  // 交换顺序值
  const tempOrder = list[index].field_order
  list[index].field_order = list[index - 1].field_order
  list[index - 1].field_order = tempOrder
  // 交换位置
  const temp = list[index]
  list[index] = list[index - 1]
  list[index - 1] = temp
  // 保存到后端
  await saveFieldConfigOrder()
}

// 下移字段
async function moveFieldConfigDown(index: number) {
  if (index === fieldConfigList.value.length - 1) return
  const list = fieldConfigList.value
  // 交换顺序值
  const tempOrder = list[index].field_order
  list[index].field_order = list[index + 1].field_order
  list[index + 1].field_order = tempOrder
  // 交换位置
  const temp = list[index]
  list[index] = list[index + 1]
  list[index + 1] = temp
  // 保存到后端
  await saveFieldConfigOrder()
}

// 保存字段顺序
async function saveFieldConfigOrder() {
  try {
    const orderList = fieldConfigList.value.map((item, index) => ({
      id: item.id,
      field_order: index + 1
    }))
    const res = await batchUpdateFieldOrder(orderList)
    if (res.code === 200) {
      ElMessage.success('顺序更新成功')
    } else {
      ElMessage.error(res.message || '顺序更新失败')
      // 重新加载
      await fetchFieldConfigList()
    }
  } catch (error) {
    /* 保存顺序失败 */
    ElMessage.error('字段顺序保存失败，请稍后重试')
    // 重新加载
    await fetchFieldConfigList()
  }
}

// 行点击事件（防止与按钮冲突）
function handleFieldConfigRowClick(row: any) {
  // 可以在这里添加行点击逻辑，如编辑字段
}

// 列宽修改
async function handleFieldConfigWidthChange(row: any) {
  try {
    // 确保列宽是数字
    let width = parseInt(row.field_width)
    if (isNaN(width) || width < 50) {
      width = 120
      row.field_width = width
    }
    const res = await updateFieldConfig(row.id, {
      field_width: width
    })
    if (res.code === 200) {
      ElMessage.success('列宽更新成功')
      // 刷新列表以应用新列宽
      await fetchFieldConfigList()
    } else {
      ElMessage.error(res.message || '列宽更新失败')
      // 重新加载
      await fetchFieldConfigList()
    }
  } catch (error) {
    console.error('列宽更新失败:', error)
    ElMessage.error('列宽保存失败，请稍后重试')
    // 重新加载
    await fetchFieldConfigList()
  }
}

// 导出配置
async function handleFieldConfigExport() {
  try {
    const res = await request.get('/customer-field-config/export/json')
    if (res.code === 200) {
      const blob = new Blob([JSON.stringify(res.data, null, 2)], { type: 'application/json' })
      const link = document.createElement('a')
      link.href = URL.createObjectURL(blob)
      link.download = 'contract_field_config_' + new Date().toISOString().slice(0, 10) + '.json'
      link.click()
      ElMessage.success('导出成功')
    } else {
      ElMessage.error(res.message || '字段配置导出失败，请稍后重试')
    }
  } catch (error) {
    /* 导出失败 */
    ElMessage.error('字段配置导出失败，请稍后重试')
  }
}

// 重置默认
async function handleFieldConfigReset() {
  try {
    await ElMessageBox.confirm(
      '确定恢复默认字段显示配置吗？',
      '确认重置',
      { type: 'warning' }
    )

    const res = await resetFieldConfig(MODULE_TYPE)
    if (res.code === 200) {
      ElMessage.success('重置成功')
      fetchFieldConfigList()
    } else {
      ElMessage.error(res.message || '重置失败')
    }
  } catch (error) {
    if (error !== 'cancel') {
      /* 重置失败 */
      ElMessage.error('字段配置重置失败，请稍后重试')
    }
  }
}

onMounted(() => { loadCustomers(); loadList(); fetchFieldConfigList() })
</script>

<style scoped>
.page-container { padding: 12px; }
.page-header { margin-bottom: 10px; }
.page-header h2 { margin: 0; font-size: 18px; }
.search-bar { display: flex; gap: 8px; margin-bottom: 12px; flex-wrap: wrap; }

.stats-panel { margin-bottom: 12px; }
.stat-card { border-radius: 6px; }
.stat-card .el-card__body { padding: 10px 14px; }
.stat-content { display: flex; align-items: center; gap: 12px; }
.stat-icon { width:44px;height:44px;border-radius:8px;display:flex;align-items:center;justify-content:center;color:#fff;flex-shrink:0; }
.stat-info { flex:1; }
.stat-value { font-size:18px;font-weight:700;color:#303133;line-height:1.2; }
.stat-label { font-size:12px;color:#909399;margin-top:2px; }

.payment-progress-ring { display:flex;align-items:center;justify-content:center; }
.ring-percent { font-size:11px;font-weight:600; }

.profit-text { color:#67c23a;font-weight:600; }
.profit-rate-bar { display:flex;align-items:center;gap:6px; }
.profit-rate-text { font-size:12px;font-weight:600;color:#67c23a;white-space:nowrap; }

.expire-warning { color:#e6a23c;font-weight:600; }
.expire-danger { color:#f56c6c;font-weight:600; }

.days-expired { color:#f56c6c;font-weight:700; }
.days-danger { color:#f56c6c;font-weight:600; }
.days-warning { color:#e6a23c;font-weight:600; }

.days-caution { color:#409eff;font-weight:500; }

.profit-analysis-card { border-radius:8px; }
.profit-item { text-align:center;padding:8px 0; }
.profit-label { font-size:13px;color:#909399;margin-bottom:6px; }
.profit-val { font-size:20px;font-weight:700; }
.profit-color { color:#67c23a; }
.cost-color { color:#909399; }

/* R11: 动态利润样式 */
.loss-color { color: #ef4444 !important; }
.profit-color { color: #10b981 !important; }

:deep(.overdue-row) { background-color: #fef0f0 !important; }

:deep(.el-table .cell) { padding: 4px 8px; }

/* R12: 续费提醒横幅 */
.renewal-alert-banner {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 14px;
  background: linear-gradient(135deg, #fff8e1, #fff3e0);
  border: 1px solid #ffc107;
  border-radius: 6px;
  margin-bottom: 12px;
  animation: slideDown 0.3s ease;
}
.alert-icon { font-size: 18px; flex-shrink: 0; }
.alert-content { flex: 1; }
.alert-title { font-weight: 600; color: #f57c00; font-size: 13px; margin-bottom: 3px; display: block; }
.alert-list { display: flex; gap: 6px; flex-wrap: wrap; }
.alert-item {
  padding: 1px 8px; border-radius: 10px; font-size: 11px; font-weight: 500;
}
.alert-critical { background: #fee; color: #d32f2f; }
.alert-warning { background: #fff8e1; color: #f57c00; }
.alert-caution { background: #e3f2fd; color: #1565c0; }
.alert-normal { background: #e8f5e9; color: #2e7d32; }
.alert-more { color: #909399; font-size: 12px; padding: 2px 6px; }
@keyframes slideDown {
  from { opacity: 0; transform: translateY(-10px); }
  to { opacity: 1; transform: translateY(0); }
}

/* 字段配置对话框样式 */
.field-config-desc {
  margin-bottom: 10px;
}
.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}
</style>
