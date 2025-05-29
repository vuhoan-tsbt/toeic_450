
-- ROLE`
INSERT INTO `role` (`created_at`, `created_by`, `modified_at`, `updated_by`, `name`) VALUES (NULL, NULL, NULL, NULL, 'ADMIN');
INSERT INTO `role` (`created_at`, `created_by`, `modified_at`, `updated_by`, `name`) VALUES (NULL, NULL, NULL, NULL, 'TEACHER');
INSERT INTO `role` (`created_at`, `created_by`, `modified_at`, `updated_by`, `name`) VALUES (NULL, NULL, NULL, NULL, 'PARENTS');
INSERT INTO `role` (`created_at`, `created_by`, `modified_at`, `updated_by`, `name`) VALUES (NULL, NULL, NULL, NULL, 'STUDENT');
INSERT INTO `role` (`created_at`, `created_by`, `modified_at`, `updated_by`, `name`) VALUES (NULL, NULL, NULL, NULL, 'SUPPORT');

-- USER`
INSERT INTO `user`(`created_at`, `created_by`, `modified_at`, `updated_by`, `address`, `avatar`, `date_of_birth`, `email`, `role_id`,`expired_time`, `first_name`, `last_name`, `otp_email`, `otp_email_created_at`, `otp_phone`, `otp_phone_created_at`, `password`, `phone`, `status`, `type` ,`user_name`)
VALUES (NULL, NULL, NULL, NULL, NULL, NULL, NULL, 'vuhoan485@gmail.com', 1 ,NULL, NULL,  NULL, NULL, NULL, NULL, NULL, '$2y$10$7oCXFs5pu4lx3PedC2DyVOjI2kIC6Jp.rrEqiyIDylUhLSS9LBrsO', NULL, 'ACTIVE', 0, NULL);

