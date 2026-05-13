<?php

namespace Database\Seeders;

use Illuminate\Database\Seeder;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Hash;

class DatabaseSeeder extends Seeder
{
    public function run(): void
    {
        // Créer un tenant
        $tenantId = DB::table('tenants')->insertGetId([
            'name' => 'Demo Tenant',
            'slug' => 'demo',
            'status' => 'active',
            'created_at' => now(),
            'updated_at' => now(),
        ]);

        // Créer un utilisateur admin
        DB::table('users')->insert([
            'tenant_id' => $tenantId,
            'email' => 'admin@brandkit.com',
            'password' => Hash::make('password123'),
            'first_name' => 'Admin',
            'last_name' => 'User',
            'role' => 'admin',
            'status' => 'active',
            'credits_balance' => 1000,
            'created_at' => now(),
            'updated_at' => now(),
        ]);

        $this->command->info('Database seeded successfully!');
        $this->command->info('Email: admin@brandkit.com');
        $this->command->info('Password: password123');
    }
}