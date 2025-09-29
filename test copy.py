from itertools import count


result = [
    {
        "name": "个人信用信息查询及提供授权书",
        "source_code": "ICE_ZLSK_36",
        "file_type": 4,
        "template_no": "10156",
        "file_path": "http://finacerouter.oss-cn-shenzhen.aliyuncs.com/credit-sign/2025-07-02/SARN4002521400_10156.pdf",
    },
    {
        "name": "非在校大学生承诺书",
        "source_code": "ICE_ZLSK_36",
        "file_type": 4,
        "template_no": "10074",
        "file_path": "http://finacerouter.oss-cn-shenzhen.aliyuncs.com/credit-sign/2025-07-02/SARN4002521400_10074.pdf",
    },
    {
        "name": "百行征信个人授权书",
        "source_code": "ICE_ZLSK_36",
        "file_type": 4,
        "template_no": "10338",
        "file_path": "http://finacerouter.oss-cn-shenzhen.aliyuncs.com/credit-sign/2025-07-03/SLN3866004403_10338.pdf",
    },
    {
        "name": "借款合同",
        "source_code": "ICE_ZLSK_36",
        "file_type": 4,
        "template_no": "10327",
        "file_path": "http://finacerouter.oss-cn-shenzhen.aliyuncs.com/credit-sign/2025-07-03/SLN3866004403_10327.pdf",
    },
    {
        "name": "融资担保服务协议",
        "source_code": "ICE_ZLSK_36",
        "file_type": 4,
        "template_no": "10329",
        "file_path": "http://finacerouter.oss-cn-shenzhen.aliyuncs.com/credit-sign/2025-07-03/SLN3866004403_10329.pdf",
    },
    {
        "name": "信用信息查询和使用授权书",
        "source_code": "ICE_ZLSK_36",
        "file_type": 4,
        "template_no": "10328",
        "file_path": "http://finacerouter.oss-cn-shenzhen.aliyuncs.com/credit-sign/2025-07-03/SLN3866004403_10328.pdf",
    },
    {
        "name": "担保函",
        "source_code": "ICE_ZLSK_36",
        "file_type": 4,
        "template_no": "10330",
        "file_path": "http://finacerouter.oss-cn-shenzhen.aliyuncs.com/credit-sign/2025-07-03/SLN3866004403_10330.pdf",
    },
    {
        "name": "个人信息承诺书",
        "source_code": "ICE_ZLSK_36",
        "file_type": 4,
        "template_no": "10331",
        "file_path": "http://finacerouter.oss-cn-shenzhen.aliyuncs.com/credit-sign/2025-07-03/SLN3866004403_10331.pdf",
    },
    {
        "name": "委托代扣授权书",
        "source_code": "ICE_ZLSK_36",
        "file_type": 4,
        "template_no": "10157",
        "file_path": "http://finacerouter.oss-cn-shenzhen.aliyuncs.com/credit-sign/2025-07-03/SLN3866004403_10157.pdf",
    },
]


name_count = len([item.get('name') for item in result if item.get('name')])
print(name_count)
