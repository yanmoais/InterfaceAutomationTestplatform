from flask import Blueprint, render_template, current_app  # 添加current_app
from common.Select_Database_Result import Select_Sql_Result

auto_report_bp = Blueprint('auto_report', __name__)

@auto_report_bp.route('/autoReport')
def auto_report():
    try:
        db = Select_Sql_Result()
        reports = db.select_test_report()
        
        current_app.logger.debug(f"获取到{len(reports)}条测试报告记录")
        processed_reports = []
        for report in reports:  # 移除enumerate，直接使用数据库ID
            try:
                # 字段映射修正
                processed_reports.append({
                    "序号": report.get("id", 0),
                    "报告名称": report.get("report_name", ""),
                    "业务线": report.get("report_lob", ""),  # 修改字段名
                    "回归资方": report.get("funds_info", ""),  # 修改字段名
                    "报告生成时间": report.get("report_time", "无记录"),
                    "负责人": report.get("leader", ""),  # 修改字段名
                    "报告路径": report.get("report_dir", ""),  # 修改字段名
                    "通过率": report.get("case_pass_rate", "0%"),
                    "用例数": report.get("case_sum", 0),  # 修改字段名
                    "通过用例数": report.get("case_pass_sum", 0),  # 修改字段名
                    "失败用例数": report.get("case_fail_sum", 0),  # 修改字段名
                    "故障用例数": report.get("case_broken_sum", 0),  # 修改字段名
                    "未知用例数": report.get("case_unknown_sum", 0),  # 修改字段名
                    "跳过用例数": report.get("case_skip_sum", 0),  # 修改字段名
                    "回归状态": "成功" if report.get("status") == 'S' else "失败"  # 修改状态判断逻辑
                })
            except Exception as e:
                current_app.logger.error(f"处理记录时发生错误：{str(e)}", exc_info=True)
                
        # 按ID升序排序
        processed_reports.sort(key=lambda x: x["序号"])
        return render_template('autoReport.html', reports=processed_reports)
    except Exception as e:
        current_app.logger.error(f"获取测试报告失败：{str(e)}", exc_info=True)
        return render_template('error.html', message=f"获取报告失败: {str(e)}"), 500