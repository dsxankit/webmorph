import RevenueKPI from '../components/widgets/RevenueKPI.vue'
import TransactionVolume from '../components/widgets/TransactionVolume.vue'
import SuccessFailureRate from '../components/widgets/SuccessFailureRate.vue'
import GatewayHealth from '../components/widgets/GatewayHealth.vue'
import GatewayLatency from '../components/widgets/GatewayLatency.vue'
import FailedTxTable from '../components/widgets/FailedTxTable.vue'
import RootCauseChart from '../components/widgets/RootCauseChart.vue'
import SettlementQueue from '../components/widgets/SettlementQueue.vue'
import RefundQueue from '../components/widgets/RefundQueue.vue'
import DisputeTickets from '../components/widgets/DisputeTickets.vue'
import FraudAlerts from '../components/widgets/FraudAlerts.vue'
import WebhookLogs from '../components/widgets/WebhookLogs.vue'
import MerchantPerformance from '../components/widgets/MerchantPerformance.vue'
import EventTimeline from '../components/widgets/EventTimeline.vue'
import AuditTrail from '../components/widgets/AuditTrail.vue'
import ExportCenter from '../components/widgets/ExportCenter.vue'
import EmergencyAlert from '../components/widgets/EmergencyAlert.vue'
import ResolutionPanel from '../components/widgets/ResolutionPanel.vue'

export const widgetRegistry = {
  revenue_kpi: RevenueKPI,
  transaction_volume: TransactionVolume,
  success_failure_rate: SuccessFailureRate,
  gateway_health: GatewayHealth,
  gateway_latency: GatewayLatency,
  failed_tx_table: FailedTxTable,
  root_cause_chart: RootCauseChart,
  settlement_queue: SettlementQueue,
  refund_queue: RefundQueue,
  dispute_tickets: DisputeTickets,
  fraud_alerts: FraudAlerts,
  webhook_logs: WebhookLogs,
  merchant_performance: MerchantPerformance,
  event_timeline: EventTimeline,
  audit_trail: AuditTrail,
  export_center: ExportCenter,
  emergency_alert: EmergencyAlert,
  resolution_panel: ResolutionPanel,
}