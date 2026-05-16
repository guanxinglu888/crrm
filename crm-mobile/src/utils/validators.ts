import * as Yup from 'yup';

export const loginSchema = Yup.object().shape({
  username: Yup.string()
    .required('请输入用户名或手机号')
    .min(3, '用户名至少3个字符')
    .max(50, '用户名最多50个字符'),
  password: Yup.string()
    .required('请输入密码')
    .min(6, '密码至少6个字符')
    .max(50, '密码最多50个字符'),
});

export const registerSchema = Yup.object().shape({
  username: Yup.string()
    .required('请输入用户名')
    .min(3, '用户名至少3个字符')
    .max(20, '用户名最多20个字符')
    .matches(/^[a-zA-Z0-9_]+$/, '只能包含字母、数字和下划线'),
  password: Yup.string()
    .required('请输入密码')
    .min(6, '密码至少6个字符')
    .matches(/^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)/, '密码需包含大小写字母和数字'),
  confirmPassword: Yup.string()
    .oneOf([Yup.ref('password')], '两次密码不一致')
    .required('请确认密码'),
  name: Yup.string()
    .required('请输入姓名')
    .min(2, '姓名至少2个字符')
    .max(20, '姓名最多20个字符'),
  phone: Yup.string()
    .required('请输入手机号')
    .matches(/^1[3-9]\d{9}$/, '请输入有效的手机号'),
});

export const customerSchema = Yup.object().shape({
  name: Yup.string().required('请输入客户名称').max(50, '名称最多50个字符'),
  company: Yup.string().required('请输入公司名称').max(100, '公司名最多100个字符'),
  phone: Yup.string()
    .required('请输入手机号')
    .matches(/^1[3-9]\d{9}$/, '请输入有效的手机号'),
  email: Yup.string().email('请输入有效的邮箱地址').optional(),
});

export const opportunitySchema = Yup.object().shape({
  name: Yup.string().required('请输入商机名称').max(100, '名称最多100个字符'),
  customer_id: Yup.number().required('请选择关联客户').positive('请选择关联客户'),
  amount: Yup.number()
    .required('请输入预计金额')
    .min(0, '金额不能为负数')
    .max(999999999, '金额超出范围'),
  stage: Yup.string().required('请选择商机阶段'),
  expected_close_date: Yup.string().required('请选择预计成交时间'),
  source: Yup.string().optional(),
  description: Yup.string().max(2000, '描述最多2000个字符').optional(),
});
