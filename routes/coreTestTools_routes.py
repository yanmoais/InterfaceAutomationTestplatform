# ... existing code ...
from itertools import count
from common.Select_Database_Result import Select_Sql_Result
from common.Update_Database_Result import Update_Sql_Result
from flask import Blueprint, request, jsonify, Response, render_template
from util_tools.Loop_result import loop_result
from util_tools.Xxl_Job_Executor import execute_xxl_job
import logging
import time
import pandas as pd
import os
import math
import yaml
from pathlib import Path


# 创建蓝图
coreTestTools_bp = Blueprint("coreTestTools", __name__)

# 其他接口也可以类似地进行错误处理和参数验证
# 配置日志
logging.basicConfig(level=logging.DEBUG)


@coreTestTools_bp.route("/get_db_repayment_plan")
def get_db_repayment_plan():
    applicationNumber = request.args.get("applicationNumber")
    if not applicationNumber:
        return jsonify({"error": "申请单号不能为空！"}), 400

    db = Select_Sql_Result()
    try:
        logging.debug(f"开始查询申请单号: {applicationNumber} 的还款计划")
        result = db.select_api_flow_zx_loan_plan_info_for_test_tools(applicationNumber)
        logging.info(f"查询结果: {result}")
        if not result or result == False:
            return jsonify({"error": "未找到还款计划信息,请检查借据号是否正确！"}), 404
        else:
            return jsonify(result)
    except Exception as e:
        logging.error(f"查询出错: {str(e)}")
        return jsonify({"error": str(e)}), 500


@coreTestTools_bp.route("/get_loan_apply_record")
def get_loan_apply_record():
    applicationNumber = request.args.get("applicationNumber")
    if not applicationNumber:
        return jsonify({"error": "申请单号不能为空！"}), 400

    db = Select_Sql_Result()
    try:
        logging.debug(f"开始查询申请单号: {applicationNumber} 的借据信息！")
        result = db.select_api_zx_loan_apply_record_tools(applicationNumber)
        logging.info(f"查询结果: {result}")
        if not result or result == False:
            return jsonify({"error": "未找到借据信息,请检查借据号是否正确！"}), 404
        else:
            return jsonify(result)
    except Exception as e:
        logging.error(f"查询出错: {str(e)}")
        return jsonify({"error": str(e)}), 500


@coreTestTools_bp.route("/modify_repayment_plan", methods=["POST"])
def modify_repayment_plan():
    xxl_job = execute_xxl_job()
    try:
        fund_provider = "HAMI_ZHONGBANG"
        data = request.get_json()
        bill_type = data.get("billType")
        application_number = data.get("applicationNumber")
        term_number = data.get("termNumber")
        compensatory = data.get("compensation")

        # 读取资方配置文件
        config_path = (
            Path(__file__).parent.parent / "config" / "fund_provider_rates.yaml"
        )
        with open(config_path, "r", encoding="utf-8") as f:
            fund_providers = yaml.safe_load(f)

        if fund_provider not in fund_providers:
            return jsonify({"error": "无效的资金方"}), 400

        if not application_number:
            return jsonify({"success": False, "message": "申请单号不能为空"}), 400

        db = Update_Sql_Result()
        compensation_day = fund_providers[fund_provider]["compensation_day"]
        print(f"当前的资方为: {fund_providers}")
        print(f"当前的资方为: {fund_provider}")
        print(f"当前的代偿日期为: {compensation_day}")
        result = db.modify_repayment_plan(
            application_number, bill_type, term_number, compensatory, compensation_day
        )
        logging.info(f"当前的代偿状态为: {compensatory}")
        time.sleep(1)
        if compensatory == "true" and bill_type == "over_due_repay":
            # 如果是true，则需要调用xxljob执行代偿打标任务
            xxl_job.update_overdue(application_number)
            time.sleep(1)
            xxl_job.update_compensation(application_number)
            time.sleep(1)
        else:
            # 如果是false，则不需要调用xxljob
            pass
        logging.info(f"修改还款计划类型为: {bill_type},修改结果为：{result}")

        if result == True and compensatory == "false":
            return jsonify({"success": True, "message": "还款计划修改成功！"})
        elif (
            result == True and compensatory == "true" and bill_type == "over_due_repay"
        ):
            return jsonify(
                {"success": True, "message": "还款计划修改成功！该期次已代偿！"}
            )
        elif (
            result == True and compensatory == "true" and bill_type != "over_due_repay"
        ):
            return jsonify({"success": True, "message": "还款计划修改成功！"})
        elif result == False:
            return jsonify({"success": False, "message": "还款计划修改失败！"}), 400
        else:
            return (
                jsonify(
                    {
                        "success": None,
                        "message": "未找到还款计划信息,请检查借据号是否正确！",
                    }
                ),
                404,
            )

    except Exception as e:
        logging.error(f"修改还款计划出错: {str(e)}")
        return (
            jsonify(
                {
                    "success": False,
                    "message": "还款计划修改失败！请检查借据号是否正确！",
                }
            ),
            500,
        )
    finally:
            # 最后都要调用一下更新任务
            xxl_job.update_overdue(application_number)



@coreTestTools_bp.route("/calculate_excel")
def calculate_excel():
    try:
        fund_provider = request.args.get("fundProvider")
        term = request.args.get("term")
        trial_amount = request.args.get("trialAmount")
        loan_date_str = request.args.get("loanDate", "")

        # 读取资方利率配置文件
        config_path = (
            Path(__file__).parent.parent / "config" / "fund_provider_rates.yaml"
        )
        with open(config_path, "r", encoding="utf-8") as f:
            fund_provider_rates = yaml.safe_load(f)

        if fund_provider not in fund_provider_rates:
            return jsonify({"error": "无效的资金方"}), 400

        # 获取资方对应利率
        # 从资方利率配置中获取当前资方的各项利率
        rates = fund_provider_rates[fund_provider]
        # 年化利率(APR)，用于计算36%年化利率的还款金额
        annual_rate = rates["annual_rate"]
        # 担保利率，用于计算标准还款金额(等额本息)
        guarantee_interest_rate = rates["guarantee_interest_rate"]
        # 资金方实际利率，用于计算资金方应收金额
        provider_rate = rates["provider_rate"]
        # 咨询费率，用于计算咨询费用
        consulting_fee_rate = rates["consulting_fee_rate"]

        if not fund_provider or not term or not trial_amount:
            return jsonify({"error": "资金方、期数、金额不能为空"}), 400

        # 转换为整数类型
        try:
            term_num = int(term)
            loan_amount = float(trial_amount)
        except ValueError:
            return jsonify({"error": "期数或金额格式不正确"}), 400

        # 处理借款日期
        from datetime import datetime, timedelta

        if loan_date_str:
            loan_date = datetime.strptime(loan_date_str, "%Y-%m-%d").date()
        else:
            loan_date = datetime.now().date()

        # 计算每期还款金额(等额本息复利计算)
        monthly_rate = guarantee_interest_rate / 100 / 12  # 使用资金方利率计算月利率
        monthly_payment = (
            math.floor(
                loan_amount
                * monthly_rate
                * (1 + monthly_rate) ** term_num
                / ((1 + monthly_rate) ** term_num - 1)
                * 100
            )
            / 100
        )

        # 计算每期36%年化利率的还款金额
        monthly_rate_36 = annual_rate / 100 / 12
        monthly_payment_36 = round(
            (loan_amount * monthly_rate_36 * (1 + monthly_rate_36) ** term_num)
            / ((1 + monthly_rate_36) ** term_num - 1),
            2,
        )

        # 计算资金方每期应收金额(使用资金方利率独立计算)
        provider_monthly_rate = provider_rate / 100 / 12
        provider_monthly_payment = round(
            loan_amount
            * provider_monthly_rate
            * (1 + provider_monthly_rate) ** term_num
            / ((1 + provider_monthly_rate) ** term_num - 1),
            2,
        )

        # 计算每期利息和本金
        remaining_principal = loan_amount
        repayment_plan = []
        for i in range(1, term_num + 1):
            # 计算还款月份
            month = loan_date.month + i
            year = loan_date.year
            if month > 12:
                month -= 12
                year += 1

            # 处理还款日
            if loan_date.day in [29, 30, 31]:
                repayment_day = 28
            else:
                repayment_day = loan_date.day

            # 确保还款日有效
            try:
                repayment_date = datetime(year, month, repayment_day).date()
            except ValueError:
                from calendar import monthrange

                _, last_day = monthrange(year, month)
                repayment_date = datetime(year, month, last_day).date()

            # 计算当期利息和本金
            interest = round((remaining_principal * provider_rate / 100 / 12), 2)

            # 计算当期应还本金
            if i == term_num:  # 最后一期特殊处理
                principal = round(remaining_principal, 2)
            else:
                principal = round(provider_monthly_payment - interest, 2)

            # 如果是最后一期，单独计算资金方期供
            if i == term_num:
                provider_monthly_payment = round(
                    round(principal, 2) + round(interest, 2), 2
                )
            else:
                provider_monthly_payment = round(
                    loan_amount
                    * provider_monthly_rate
                    * (1 + provider_monthly_rate) ** term_num
                    / ((1 + provider_monthly_rate) ** term_num - 1),
                    2,
                )

            repayment_plan.append(
                {
                    # 当前还款期数
                    "term": i,
                    # 本期还款日期，格式为YYYY-MM-DD
                    "repayment_date": repayment_date.strftime("%Y-%m-%d"),
                    # 年化利率24%时的每期还款金额
                    "installment_24": str(monthly_payment),
                    # 资金方期供，最后一期会单独计算
                    "provider_installment": str(provider_monthly_payment),
                    # 本期开始时的剩余本金，保留两位小数
                    "initial_principal": str(round(remaining_principal, 2)),
                    # 本期偿还的本金金额
                    "principal": str(principal),
                    # 本期产生的利息金额
                    "interest": str(interest),
                    # 担保费用，按借款金额的0.5%计算，保留两位小数
                    "guarantee_fee": str(
                        round(monthly_payment - principal - interest, 2)
                    ),
                    # 年化利率36%时的每期还款金额，在24%年化利率的基础上上浮5%，保留两位小数
                    "installment_36": str(monthly_payment_36),
                    # 咨询费用,36%年化利率的还款金额减去24%年化利率的还款金额，保留两位小数
                    "consulting_fee": str(
                        round(monthly_payment_36 - monthly_payment, 2)
                    ),
                }
            )

            # 更新剩余本金
            remaining_principal -= principal

        # 计算到期日期(最后一期还款日)
        due_date = (
            repayment_plan[-1]["repayment_date"]
            if repayment_plan
            else loan_date.strftime("%Y-%m-%d")
        )

        result = {
            "loan_amount": trial_amount,  # 借款金额，即用户输入的试算金额
            "annual_rate": annual_rate,  # 年利率，当前设定为36%
            "guarantee_interest_rate": guarantee_interest_rate,  # 担保利率，设定为12%
            "start_date": loan_date.strftime(
                "%Y-%m-%d"
            ),  # 使用借款日期作为起息日期，格式为YYYY-MM-DD
            "due_date": due_date,  # 到期日期，即最后一期的还款日
            "standard_installment": str(
                monthly_payment
            ),  # 标准每期还款金额，采用等额本息计算得出
            "term": term,  # 借款期数，用户输入的期数
            "provider_rate": provider_rate,  # 资金方利率，设定为12%
            "consulting_fee_rate": consulting_fee_rate,  # 咨询费率，设定为12%
            "repayment_method": "等额本息",  # 还款方式，此处为等额本息
            "daily_interest_days": "360",  # 日利息计算天数，一年按360天计算
            "period_interest_days": "30",  # 每期利息计算天数，每月按30天计算
            "repayment_plan": repayment_plan,  # 还款计划，包含每期的还款详情
        }

        return jsonify(result)

    except Exception as e:
        logging.error(f"Excel试算出错: {str(e)}")
        return jsonify({"error": str(e)}), 500


@coreTestTools_bp.route("/resign_documents")
def resign_documents():
    actionType = None
    applicationNumber = request.args.get("applicationNumber")
    actionType = request.args.get("actionType")
    logging.info(f"当前重签的状态为：{actionType}")
    if not applicationNumber:
        return jsonify({"error": "申请单号不能为空！"}), 400
    db = Select_Sql_Result()
    up_db = Update_Sql_Result()
    xxl_job = execute_xxl_job()
    loop_util = loop_result()
    try:
        # 查询数据库获取签章文件列表
        result = db.select_zl_file_info(applicationNumber)
        user_id = db.select_user_id(applicationNumber)
        if not result or result == False:
            return jsonify({"error": "未找到签章文件信息"}), 404
        else:
            # 处理是否需要签章，如果是则走重签逻辑，否则直接拉取数据反显
            files = []
            if actionType == "fcheck":
                for row in result:
                    files.append(
                        {
                            "fileName": row["name"],  # 文件名称
                            "channel": row["source_code"],  # 渠道
                            "fileType": row["file_type"],  # 文件类型
                            "userId": user_id,  # 用户ID
                            "applicationNumber": applicationNumber,  # 申请单号
                            "agreementNumber": row["template_no"],  # 协议编号
                            "filePath": row["file_path"],  # 文件路径
                        }
                    )
                logging.info(f"获取到签章文件数据为：{files}")
            else:
                # 执行更新sql
                up_db.modify_funds_sign_files(applicationNumber)
                # 执行签章调度任务
                xxl_job.apply_loan_sign_xxljob()
                # 轮询签章任务是否为S，是则跳出取数据
                result = loop_util.loop_api_sign_file_result(applicationNumber)
                if not result or result == False:
                    return jsonify({"error": "未找到签章文件信息"}), 404
                else:
                    files = []
                    for row in result:
                        files.append(
                            {
                                "fileName": row["name"],  # 文件名称
                                "channel": row["source_code"],  # 渠道
                                "fileType": row["file_type"],  # 文件类型
                                "userId": user_id,  # 用户ID
                                "applicationNumber": applicationNumber,  # 申请单号
                                "agreementNumber": row["template_no"],  # 协议编号
                                "filePath": row["file_path"],  # 文件路径
                            }
                        )
                        logging.info(f"获取到签章文件数据为：{files}")
            return jsonify(files)
    except Exception as e:
        logging.error(f"查询签章文件出错: {str(e)}")
        return jsonify({"error": str(e)}), 500
